"""Prepare inspectable explanation evidence without API calls or new embeddings."""
import argparse
import hashlib
from collections import Counter
import json
from pathlib import Path

import networkx as nx
import numpy as np
import contents_lib as cl
import graph_lib as gl
import recommendation_reasons_lib as rl


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',nargs='?',default='recommendation_reasons_config.json')
    parser.add_argument('--stage',choices=['test','val'],default='test')
    args=parser.parse_args()
    options=cl.read_json(args.config)
    settings=cl.read_json(options['experiment_config'])
    config=cl.read_json(settings['contents_config'])
    source=Path(config['contents']['output_dir'])
    if cl.read_json(source/'manifest.json')['config']!=config:raise ValueError('Contents configuration changed')
    result_dir=Path(settings['output_dir'])
    evaluation=cl.read_json(result_dir/'evaluation_all.json')
    if evaluation['settings']!=settings:raise ValueError('Experiment settings changed; rerun evaluation')
    scores=cl.read_csv(result_dir/'recommendations_all.csv')
    requests={(r['stage'],r['user_id']):r for r in cl.load_requests(config)}
    raw=Path(config['contents']['raw_text_dir'])
    prefix=config['id_prefixes']
    books={prefix['book']+r['book_id']:r for r in cl.read_csv(raw/'books.csv').to_dict('records')}
    posts={prefix['post']+r['post_id']:r for r in cl.read_csv(raw/'posts.csv').to_dict('records')}
    comments={prefix['comment']+r['comment_id']:r for r in cl.read_csv(raw/'comments.csv').to_dict('records')}
    rooms={}
    if config['contents'].get('include_rooms'):
        rooms={prefix['room']+r['room_id']:r for r in cl.read_csv(raw/config['contents'].get('rooms_file','rooms.csv')).to_dict('records')}
    arrays=gl.load_relation_arrays(config,config['split_dir'],'b_t' if args.stage=='test' else 'b_tr')
    weights=cl.read_json(settings['ppr_weights'])
    if evaluation['weights_sha256'] != hashlib.sha256(Path(settings['ppr_weights']).read_bytes()).hexdigest():
        raise ValueError('PPR weights changed since evaluation; rerun the experiment')
    # Use exactly the graph used by PPR, including every relation and extra multiplier.
    ppr_graph=gl.RecommendationEngine(gl.build_graph(config,arrays,weights),settings['ppr_alpha']).graph
    transitions=rl.full_transition_probabilities(ppr_graph)
    full=nx.DiGraph()
    # Only auditable semantic relations; latent codes, aliases, publishers and other users are excluded.
    allowed_relations={'user_book','user_post','user_post_like','user_saved_feed','user_comment','comment_post','post_book','book_author'}
    if config['contents'].get('include_rooms'):allowed_relations.update({'user_room','room_book'})
    for rel in config['relations']:
        if rel['name'] not in allowed_relations:continue
        for row in arrays[rel['name']]:
            multiplier=float(row[2]) if rel.get('extra_weight_col') else 1.0
            for a,b,w,direction in [(row[0],row[1],weights[rel['weight_key']],'forward'),
                                    (row[1],row[0],weights[rel['weight_key_back']],'reverse')]:
                w=float(w)*multiplier
                if w<=0:continue
                if not full.has_edge(a,b):full.add_edge(a,b,relations=[])
                full[a][b]['relations'].append(dict(type=rel['name'],direction=direction,weight=float(w)))
    prepared=[]
    selected=scores[(scores.stage==args.stage)&(scores['rank'].astype(int)<=options['top_n'])]
    semantic=options.get('semantic_interest_retrieval',False)
    interest_vectors={};book_vectors={}
    if semantic:
        profiles={}
        for user in selected.user_id.unique():
            req=requests[(args.stage,user)]
            profiles[user]=cl.read_json(source/'profiles'/f"{req['profile_key']}.json")['profile']
        texts=sorted({i['text'] for p in profiles.values() for field in ('interests','preferences') for i in p[field]})
        cache_key=cl.digest(dict(model=config['contents']['embedding_model'],texts=texts))
        cache=source/f'interest_vectors_{cache_key}.npz'
        if cache.exists():
            with np.load(cache,allow_pickle=False) as data:vectors=data['embedding']
        else:
            from sentence_transformers import SentenceTransformer
            model=SentenceTransformer(config['contents']['embedding_model'])
            vectors=model.encode(texts,batch_size=16,normalize_embeddings=True,show_progress_bar=True)
            np.savez(cache,embedding=vectors)
        interest_vectors=dict(zip(texts,cl.normalized(vectors)))
        with np.load(config['contents']['book_embeddings'],allow_pickle=False) as data:
            book_vectors=dict(zip([prefix['book']+str(x) for x in data['book_id']],cl.normalized(data['embedding'])))
    for user, group in selected.groupby('user_id'):
        request=requests[(args.stage,user)]
        evidence={e['id']:e for e in request['evidence']}
        profile=cl.read_json(source/'profiles'/f"{request['profile_key']}.json")['profile']
        full_profile_text=cl.profile_text(profile,request['evidence'])
        evidence_nodes={}
        node_text={user:dict(type='user')}
        allowed={user}|set(books)
        for book_id,book in books.items():
            node_text[book_id]=dict(type='book',title=book['title'],description=book['description'][:options['text_limit']])
        for eid,item in evidence.items():
            kind,raw_id=eid.split(':',1)
            node=prefix[{'post':'post','comment':'comment','book':'book','room':'room'}[kind]]+raw_id
            evidence_nodes[node]=[eid]
            allowed.add(node)
            if kind!='book':node_text[node]=dict(type=kind,title=item.get('title',''),content=item.get('content',''),actions=item['actions'])
            if kind=='comment':
                parent=prefix['post']+comments.get(node,{}).get('post_id','')
                # Parent is a structural bridge; its body is not disclosed unless directly observed.
                if parent in posts and cl.stamp(posts[parent]['created_at'])<cl.stamp(request['cutoff']):
                    allowed.add(parent)
                    node_text.setdefault(parent,dict(type='post',content='[원문 비공개: 댓글 연결 문맥 노드]'))
        for node, data in full.nodes(data=True):
            if node.startswith(prefix['author']):
                allowed.add(node);node_text[node]=dict(type='author',name=node[len(prefix['author']):])
        graph={}
        for a,b,data in full.edges(data=True):
            if a in allowed and b in allowed:
                graph.setdefault(a,{})[b]=data['relations']
        for row in group.to_dict('records'):
            target=row['book_id']
            paths,truncated=rl.find_paths(graph,user,target,node_text,evidence_nodes,
                                          options['max_path_edges'],options['max_expansions'],options['max_paths'],
                                          transitions=transitions,damping_factor=settings['ppr_alpha'])
            for path in paths:
                path['activity_evidence']=[evidence[eid] for eid in path['evidence_ids']]
            content=[]
            description=node_text[target]['description']
            if description:
                for field in ('interests','preferences'):
                    for item in profile[field]:
                        refs=[evidence[eid] for eid in item['evidence_ids'][:3]]
                        similarity=rl.overlap(item['text'],books[target]['title']+' '+description, query_coverage=True)
                        topic_similarity=rl.overlap(item.get('topic',item['text']),books[target]['title']+' '+description, query_coverage=True)
                        global_cosine=float(row['content_score']) if row.get('content_score') else -1
                        semantic_score=float(interest_vectors[item['text']] @ book_vectors[target]) if semantic else None
                        keep=(semantic_score>=options.get('min_interest_cosine',0.45)) if semantic else ((global_cosine>=options['min_profile_cosine'] and similarity>=options['min_text_overlap']) or topic_similarity>=options.get('min_topic_overlap',0.25))
                        if keep:
                            content.append(dict(profile_field=field,profile_text=item['text'],overlap=similarity,topic_overlap=topic_similarity,interest_cosine=semantic_score,evidence=refs))
                content=sorted(content,key=lambda x:-(x['interest_cosine'] if semantic else x['overlap']))[:options['max_content_items']]
            payload=dict(stage=args.stage,user_id=user,rank=int(row['rank']),book_id=target,
                         book=node_text[target],cutoff=request['cutoff'],paths=paths,content_evidence=content,
                         user_profile=profile,user_profile_text=full_profile_text,
                         book_metadata={k:books[target][k] for k in ('author_name','publisher','best_seller') if books[target].get(k)},
                         negative_preferences=profile['negative_preferences'],
                         path_search_limited=truncated,profile_cosine=row.get('content_score'),
                         note='경로는 연결 근거이며 PPR의 실제 이동이나 인과 기여도가 아닙니다.')
            if options.get('reason_style'):payload['reason_style']=options['reason_style']
            payload['path_selection']=dict(method='transition_best_first_v1',max_paths=options['max_paths'],
                max_edges=options['max_path_edges'],score_formula='alpha**edges * product(full_graph_transition_probabilities)',
                damping_factor=settings['ppr_alpha'],normalization_scope='complete PPR graph before explanation filtering',
                note='Top paths only within auditable simple-path restrictions; expansion limits may truncate search. Not a final PPR attribution percentage.')
            payload['allowed_path_ids']=[p['path_id'] for p in paths]
            payload['allowed_content_evidence_ids']=sorted({e['id'] for c in content for e in c['evidence']})
            quotes=[]
            for c in content:
                windows=[description[i:i+140] for i in range(0,max(1,len(description)),70)]
                quote=max(windows,key=lambda w:rl.overlap(c['profile_text'],w,query_coverage=True))
                if quote and quote not in quotes:quotes.append(quote)
            payload['book_quote_options']=quotes or ([description[:140]] if description else [])
            payload['available_source']=rl.availability(paths,content)
            key=rl.request_key(payload,options['llm_model'])
            prepared.append(dict(key=key,payload=payload))
    output=Path(options['output_dir'])
    cl.write_json(output/f'evidence_{args.stage}.json',dict(options=options,requests=prepared))
    print(f'Prepared {len(prepared)} recommendations, availability={dict(Counter(r["payload"]["available_source"] for r in prepared))}')
    print('Path evidence retained; content/insufficient use the full profile, with book_info/default fallbacks.')


if __name__=='__main__':main()
