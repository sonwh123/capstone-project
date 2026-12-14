"""Bounded explanation paths, grounded content retrieval and response validation.
Paths are supporting connections, not causal PPR attributions.
"""
import heapq
import math
import json
import re

def reason_prompts():
    from pathlib import Path
    folder=Path(__file__).resolve().parent/'prompts'/'recommendation_reasons'
    return {name:(folder/f'{name}.txt').read_text(encoding='utf-8')
            for name in ('common','both','path','profile_book','book_info')}


def prompt_for(route):
    prompts=reason_prompts()
    return prompts['common']+'\n'+prompts[route]


def request_key(payload,model):
    # All downstream prompts participate: editing fallback wording invalidates cache too.
    import contents_lib as cl
    return cl.digest(dict(payload=payload,model=model,prompts=reason_prompts(),pipeline_version='execution_trace_v1'))


SYSTEM_PROMPT=reason_prompts()['common'] # compatibility for old, offline audit tools


def response_format(payload):
    """Specify structured generation output; no post-generation quality validation.

    Reference: https://developers.openai.com/api/docs/guides/structured-outputs
    The schema describes citation fields; length and tone are prompt instructions.
    """
    if not payload.get('reason_style'):
        return {'type':'json_object'}
    from sentence_grounding import response_schema
    return response_schema(payload)



def overlap(a, b, query_coverage=False):
    def grams(text):
        text = re.sub(r'\s+', '', str(text).lower())
        return {text[i:i+2] for i in range(len(text)-1)}
    x, y = grams(a), grams(b)
    return len(x & y)/max(1, len(x) if query_coverage else len(x | y))


def full_transition_probabilities(ppr_graph):
    """Normalize the ACTUAL complete PPR DiGraph before explanation filtering.

    The caller must supply RecommendationEngine.graph: parallel relations and
    per-row multipliers (e.g. room progress) are already aggregated there.
    Dangling rows have no real-edge explanation transitions.
    """
    transitions={}
    for source in ppr_graph:
        outgoing=list(ppr_graph[source].items())
        weights=[float(data.get('weight',1.0)) for _,data in outgoing]
        if any(not math.isfinite(w) or w<0 for w in weights):
            raise ValueError('PPR transition weights must be finite and nonnegative')
        total=sum(weights)
        transitions[source]={target:dict(probability=weight/total,weight=weight,outgoing_weight=total)
                             for (target,_),weight in zip(outgoing,weights) if total>0 and weight>0}
    return transitions


def find_paths(graph, user, target, node_text, evidence_nodes, max_edges=4,
               max_expansions=5000, max_paths=4, *, transitions, damping_factor=0.8):
    """Best-first top-K simple paths in the permitted explanation graph.

    Score = alpha**hops * product(P(v|u)) using full-graph transition probabilities.
    A partial path's score bounds every extension, so completed paths pop in score
    order unless the expansion budget is hit. No activity-anchor diversity filter:
    four distinct node paths may start from the same activity. This is not a
    decomposition of final PPR mass (cycles/restarts/longer walks are omitted).
    """
    if not 0<damping_factor<1 or min(max_edges,max_expansions,max_paths)<=0:
        raise ValueError('Use alpha in (0,1) and positive path limits')
    queue=[(-1.0,(user,),1.0)]
    selected=[];expanded=0;limited=False
    while queue and len(selected)<max_paths:
        negative_score,path,product=heapq.heappop(queue)
        if len(path)>1 and path[-1]==target:
            steps=[]
            for source,destination in zip(path,path[1:]):
                transition=transitions[source][destination]
                steps.append(dict(source=source,target=destination,
                                  transition_probability=transition['probability'],
                                  edge_weight=transition['weight'],
                                  full_outgoing_weight=transition['outgoing_weight'],
                                  relations=graph[source][destination]))
            selected.append(dict(path_id=f'path:{len(selected)+1}',
                nodes=[dict(node_id=node,**node_text.get(node,{})) for node in path],
                relations=[graph[a][b] for a,b in zip(path,path[1:])],
                transitions=steps,evidence_ids=evidence_nodes[path[1]],edges=len(path)-1,
                transition_probability_product=product,damping_factor=damping_factor,
                path_score=-negative_score))
            continue
        if len(path)-1>=max_edges:
            continue
        if expanded>=max_expansions:
            limited=True
            break
        expanded+=1
        for neighbor in sorted(graph.get(path[-1],{})):
            if neighbor in path or (len(path)==1 and neighbor not in evidence_nodes):
                continue
            transition=transitions.get(path[-1],{}).get(neighbor)
            if transition is None or transition['probability']<=0:
                continue
            probability=transition['probability']
            if not math.isfinite(probability) or probability>1:
                raise ValueError('Invalid transition probability')
            current=path+(neighbor,)
            current_product=product*probability
            score=damping_factor**(len(current)-1)*current_product
            heapq.heappush(queue,(-score,current,current_product))
    return selected,limited


def availability(paths, content):
    return 'both' if paths and content else 'path' if paths else 'content' if content else 'insufficient'


def canonical_result(result, payload=None):
    if not isinstance(result, dict):
        return result
    result = dict(result)
    if 'reasons' in result:
        from sentence_grounding import aggregate
        result = aggregate(result, payload)
    if payload is not None and result.get('reason_source')=='both' and 'explanation_type' not in result:
        content_ids={e['id'] for c in payload['content_evidence'] for e in c['evidence']}
        path_ids=result.get('path_ids',[])
        refs=result.get('evidence_ids',[])
        if isinstance(path_ids,list) and isinstance(refs,list) and all(isinstance(x,str) for x in path_ids+refs):
            path_refs={eid for path in payload['paths'] if path['path_id'] in path_ids for eid in path.get('evidence_ids',[])}
            if path_refs and not set(refs).intersection(content_ids) and set(refs).issubset(path_refs):
                result['reason_source']='path' # cited support is a path, not an independent content item
    if result.get('reason_source') == 'insufficient':
        result.update(reason_bullets=[],path_ids=[],evidence_ids=[],book_quote='')
    bullets = result.get('reason_bullets')
    result['reason'] = ('근거 부족' if result.get('reason_source') == 'insufficient' else
                        '\n'.join('- ' + b for b in bullets) if isinstance(bullets, list) and all(isinstance(b,str) for b in bullets) else '')
    return result


def _validate_all(result, payload):
    errors=[]
    if not isinstance(result, dict):
        return ['Output must be a JSON object']
    source=result.get('reason_source')
    if source not in ('both','path','content','insufficient'):
        return ['Invalid reason_source']
    bullets=result.get('reason_bullets')
    if not isinstance(bullets,list) or not all(isinstance(b,str) for b in bullets):
        errors.append('reason_bullets must be a list of strings')
        bullets=[]
    if source=='insufficient':
        if bullets:errors.append('Insufficient output must have no bullets')
    elif not 1 <= len(bullets) <= 3:
        errors.append('Use 1 to 3 short reason bullets')
    if any(not b.strip() or len(b)>40 or '\n' in b or '\r' in b or b.lstrip().startswith(('-', '•', '*')) for b in bullets):
        errors.append('Each bullet must be a single unprefixed line of 1 to 40 characters')
    style=payload.get('reason_style')
    if style and source!='insufficient':
        if len(bullets)!=style['bullet_count']:errors.append('Use exactly 3 reason bullets')
        if any(not style['min_chars']<=len(b)<=style['max_chars'] or b!=b.strip() for b in bullets):
            errors.append(f'Each reason must contain 20 to 30 characters including spaces; actual character counts={[len(b) for b in bullets]}')
        if style.get('tone')=='haeyo' and any(not re.sub(r'[.!?。！？…]+$','',b.strip()).endswith('요') for b in bullets):
            errors.append('Use 해요체 ending in 요 for every reason')
    if len(set(bullets))!=len(bullets):errors.append('Duplicate reason bullets')
    generic={'저장한 글과 같은 주제','관심 있는 작가의 다른 작품','관심 주제와 비슷한 책'}
    if any(b.strip().rstrip('.요') in generic or b.strip() in generic for b in bullets):
        errors.append('Use concrete topic/author/technology instead of generic reason')
    reason=result.get('reason')
    if not isinstance(reason,str) or not reason.strip():errors.append('Missing reason')
    path_ids=result.get('path_ids'); evidence_ids=result.get('evidence_ids')
    quote=result.get('book_quote')
    if not isinstance(path_ids,list) or not all(isinstance(x,str) for x in path_ids):
        errors.append('Invalid path_ids');path_ids=[]
    if not isinstance(evidence_ids,list) or not all(isinstance(x,str) for x in evidence_ids):
        errors.append('Invalid evidence_ids');evidence_ids=[]
    allowed_paths={p['path_id'] for p in payload['paths']}
    content_ids={e['id'] for item in payload['content_evidence'] for e in item['evidence']}
    selected_path_ids={eid for p in payload['paths'] if p['path_id'] in path_ids for eid in p.get('evidence_ids',[])}
    allowed_evidence=content_ids | selected_path_ids
    if set(path_ids)-allowed_paths:errors.append('Unknown path IDs')
    if payload.get('path_selection',{}).get('method')=='transition_best_first_v1':
        reviews=result.get('path_reviews')
        if not isinstance(reviews,list):
            errors.append('path_reviews must assess every provided path');reviews=[]
        assessed=[];approved=set()
        for review in reviews:
            if not isinstance(review,dict):
                errors.append('Each path review must be an object');continue
            pid=review.get('path_id');suitable=review.get('suitable');why=review.get('reason')
            if not isinstance(pid,str) or pid not in allowed_paths:
                errors.append('Path review cites unknown path ID');continue
            assessed.append(pid)
            if not isinstance(suitable,bool):errors.append('Path review suitable must be a boolean')
            if not isinstance(why,str) or not why.strip():errors.append('Path review needs a rationale')
            if suitable is True:approved.add(pid)
        if set(assessed)!=allowed_paths or len(assessed)!=len(set(assessed)):
            errors.append('Assess every candidate path exactly once')
        if set(path_ids)-approved:errors.append('Selected paths must be approved in path_reviews')
    if set(evidence_ids)-allowed_evidence:errors.append('Unknown content evidence IDs')
    if source in ('both','path') and not path_ids:errors.append('Path explanation needs path IDs')
    if source in ('both','content'):
        if not set(evidence_ids).intersection(content_ids):errors.append('Content explanation needs content evidence IDs')
        if not isinstance(quote,str) or not quote.strip() or len(quote)>160 or quote not in payload['book'].get('description',''):
            errors.append('book_quote must be an exact excerpt of supplied book description')
    if source=='path' and set(evidence_ids)-selected_path_ids:errors.append('Path-only evidence IDs must belong to selected paths')
    if source=='content' and path_ids:errors.append('Content-only output must not cite paths')
    records=[e for item in payload['content_evidence'] for e in item['evidence'] if e['id'] in evidence_ids]
    records += [e for p in payload['paths'] if p['path_id'] in path_ids for e in p.get('activity_evidence',[])]
    actions={a.get('type') for e in records for a in e.get('actions',[])}
    joined=' '.join(bullets)
    if any(word in joined for word in ('노벨','수상','베스트셀러','명작')):errors.append('Do not use award or promotional claims as personal recommendation reasons')
    if not actions.intersection({'write_post','write_comment'}) and any(word in joined for word in ('감상 후','읽었','읽은','감동받','공감했','공감하')):
        errors.append('Like/save/participation alone does not establish personal reading or emotional experience')
    if '저장' in joined and not actions.intersection({'save_book','save_feed'}):errors.append('No save action supports the wording')
    if re.search(r'좋아요(?:를|한|하신|하셨|했|해\s*주|\s*(?:누|눌|표시))', joined) and 'like_post' not in actions:errors.append('No like action supports the wording')
    if '댓글' in joined and 'write_comment' not in actions:errors.append('No comment action supports the wording')
    if '참여' in joined and 'join_room' not in actions:errors.append('No room participation supports the wording')
    if any(word in joined for word in ('작성','남긴')) and not actions.intersection({'write_post','write_comment'}):errors.append('No authored action supports the wording')
    if source=='insufficient' and (reason!='근거 부족' or path_ids or evidence_ids or quote):
        errors.append('Insufficient output must say 근거 부족 with empty references')
    if 'reasons' in result:
        from sentence_grounding import validate_sentences
        errors.extend(validate_sentences(result, payload))
    return errors


def validate(result, payload):
    """Legacy/offline audit only. Generation and CSV export never call this."""
    return _validate_all(result,payload)
