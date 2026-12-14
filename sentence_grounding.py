"""Sentence-level citation contract built ONLY from already collected evidence.

No retrieval, ranking, graph or path selection happens in this module.
The active workflow generates and saves without quality validation or review calls.
"""
import copy
import json
import re

ROLES = ['user_interest', 'book_connection', 'expected_benefit']
def sources(payload):
    """Separate own text, parent context and linked-book text without new fetching."""
    result = {}
    def add(source_id, kind, text, actions=(), owner='other', evidence_id=None):
        if not isinstance(text, str) or not text.strip():
            return
        value = dict(source_id=source_id, kind=kind, text=text,
                     actions=sorted(set(actions)), text_author=owner, evidence_id=evidence_id)
        if source_id in result:
            result[source_id]['actions'] = sorted(set(result[source_id]['actions']) | set(actions))
        else:
            result[source_id] = value
    records = [e for c in payload['content_evidence'] for e in c['evidence']]
    records += [e for p in payload['paths'] for e in p.get('activity_evidence', [])]
    for e in records:
        eid = e['id']
        actions = [a['type'] for a in e.get('actions', [])]
        owner = 'user' if set(actions) & {'write_post', 'write_comment'} else 'other'
        text = e.get('content') or e.get('description') or e.get('title', '')
        add(eid, 'activity', text, actions, owner, eid)
        add(eid + ':context', 'context', e.get('parent_post_context'), evidence_id=eid)
        book = e.get('book') or {}
        add(eid + ':book', 'linked_book', book.get('description'), evidence_id=eid)
    add('user_profile','user_profile',payload.get('user_profile_text'),owner='profile_summary')
    add('target_book', 'target_book', payload['book'].get('description'), owner='catalog')
    metadata=payload.get('book_metadata',{})
    metadata_text='\n'.join(f'{k}: {v}' for k,v in metadata.items() if v is not None and str(v).strip())
    if payload.get('book',{}).get('title'):
        metadata_text='title: '+payload['book']['title']+'\n'+metadata_text
    add('target_book_metadata','book_metadata',metadata_text,owner='catalog')
    return result


def quote_options(text):
    # Every option is an exact contiguous source excerpt, never synthesized text.
    parts=re.split(r'(?<=[.!?。！？])\s+|["\\\r\n\t]+', text)
    return list(dict.fromkeys(part[i:i+140] for part in parts if part.strip()
                             for i in range(0,len(part),140) if part[i:i+140].strip()))


def generation_payload(payload, route=None):
    data = copy.deepcopy(payload)
    data['sentence_sources'] = list(sources(payload).values())
    for source in data['sentence_sources']:
        source['quote_options']=quote_options(source['text'])
    route=route or generation_route(payload)
    data['reason_contract'] = 'code_routed_explanations_v2'
    data['generation_route']=route
    allowed={'activity','context','linked_book','target_book','book_metadata'} if route in ('both','path') else {'user_profile','target_book','book_metadata'} if route=='profile_book' else {'target_book','book_metadata'}
    data['sentence_sources']=[src for src in data['sentence_sources'] if src['kind'] in allowed]
    if route not in ('both','path'):
        data['paths']=[]
    if route=='book_info':
        for field in ('user_profile','user_profile_text','negative_preferences'):
            data.pop(field,None)
    # Remove duplicated full text from the LLM envelope, not the prepared evidence.
    data.pop('content_evidence',None)
    data['book']={k:v for k,v in payload['book'].items() if k!='description'}
    for path in data['paths']:
        path.pop('activity_evidence',None)
        path['nodes']=[{k:v for k,v in n.items() if k not in ('description','content')} for n in path.get('nodes',[])]
    return data


def generation_route(payload):
    source=payload.get('available_source')
    return source if source in ('both','path') else 'profile_book'


def response_schema(payload, route=None):
    route=route or generation_route(payload)
    catalog=sources(payload)
    def optional_citation(kinds):
        variants=[dict(type='object',properties={
            'source_id':dict(type='string',enum=[sid]),
            'quote':dict(type='string',enum=quote_options(src['text']))},
            required=['source_id','quote'],additionalProperties=False)
            for sid,src in catalog.items() if src['kind'] in kinds]
        return dict(anyOf=variants+[dict(type='null')])
    path_ids=[p['path_id'] for p in payload['paths']] if route in ('both','path') else []
    refs=dict(type='object',properties={
        'activity':optional_citation({'activity'} if route in ('both','path') else set()),
        'profile':optional_citation({'user_profile'} if route=='profile_book' else set()),
        'book':optional_citation({'target_book','book_metadata'})},
        required=['activity','profile','book'],additionalProperties=False)
    sentence=dict(type='object',properties={
        'role':dict(type='string',enum=['book_overview','book_features','reading_suggestion'] if route=='book_info' else ROLES),
        'text':dict(type='string'), 'citations':refs,
        'path_ids':dict(type='array',items=dict(type='string',enum=path_ids) if path_ids else dict(type='string'),maxItems=len(path_ids))},
        required=['role','text','citations','path_ids'],additionalProperties=False)
    full=dict(type='array',items=sentence,minItems=3,maxItems=3)
    reasons_schema=full if route=='book_info' else dict(anyOf=[full,dict(type='array',items=sentence,maxItems=0)])
    props=dict(reason_source=dict(type='string',enum=['content' if route=='profile_book' else route]),
        connection_found=dict(type='boolean'),fallback_reason=dict(type='string'),reasons=reasons_schema)
    return dict(type='json_schema',json_schema=dict(name='typed_recommendation_reasons',strict=True,
        schema=dict(type='object',properties=props,required=list(props),additionalProperties=False)))


def aggregate(result, payload):
    """Keep the old CSV/UI interface while storing detailed sentence provenance."""
    result = copy.deepcopy(result)
    sentences = result.get('reasons')
    if not isinstance(sentences, list):
        return result
    for sentence in sentences:
        if isinstance(sentence,dict) and isinstance(sentence.get('citations'),dict):
            sentence['citations']=[c for c in sentence['citations'].values() if c is not None]
    catalog = sources(payload) if payload else {}
    result['explanation_type']=result.get('reason_source','')
    result['personalized']=result.get('reason_source') in ('both','path','content')
    result['generation_route']=generation_route(payload) if payload else 'unknown'
    result['reason_bullets'] = [s.get('text','') for s in sentences if isinstance(s,dict)]
    result['path_ids'] = sorted({pid for s in sentences if isinstance(s,dict)
                                 for pid in s.get('path_ids',[]) if isinstance(pid,str)})
    citations = [c for s in sentences if isinstance(s,dict) for c in s.get('citations',[]) if isinstance(c,dict)]
    result['evidence_ids'] = sorted({catalog[c['source_id']]['evidence_id'] for c in citations
        if isinstance(c.get('source_id'),str) and c['source_id'] in catalog
        and catalog[c['source_id']]['kind']=='activity'})
    result['book_quote'] = next((c.get('quote','') for c in citations if c.get('source_id')=='target_book'), '')
    return result


def validate_sentences(result, payload):
    errors = []
    sentences = result.get('reasons')
    if not isinstance(sentences,list):
        return ['reasons must be a list']
    if result.get('reason_source')=='insufficient':
        return ['Insufficient output must have no sentence claims'] if sentences else []
    if len(sentences)!=3:
        return ['Use exactly three sentence objects']
    catalog=sources(payload)
    paths={p['path_id']:p for p in payload['paths']}
    selected=set(result.get('path_ids',[]))
    for i,s in enumerate(sentences):
        prefix=f'reasons[{i}]'
        if not isinstance(s,dict):
            errors.append(f'{prefix}: must be an object');continue
        if s.get('role')!=ROLES[i]:errors.append(f'{prefix}: wrong role/order')
        text=s.get('text','')
        refs=s.get('citations')
        if not isinstance(refs,list) or not refs:
            errors.append(f'{prefix}: citations required');refs=[]
        cited=[]
        for c in refs:
            if not isinstance(c,dict) or not isinstance(c.get('source_id'),str) or c['source_id'] not in catalog:
                errors.append(f'{prefix}: unknown source ID');continue
            src=catalog[c['source_id']];cited.append(src)
            quote=c.get('quote')
            if not isinstance(quote,str) or not quote.strip() or not 1<=len(quote)<=160 or quote not in src['text']:
                errors.append(f'{prefix}: quote is not an exact 1..160 character excerpt of its source')
        kinds={c['kind'] for c in cited}
        if i in (0,1) and 'activity' not in kinds:errors.append(f'{prefix}: actual user activity citation required')
        if i in (1,2) and 'target_book' not in kinds:errors.append(f'{prefix}: target book citation required')
        activities=[c for c in cited if c['kind']=='activity']
        actions={a for c in activities for a in c['actions']}
        if isinstance(text,str):
            checks=[(r'좋아요',{'like_post'},'like'),(r'저장',{'save_book','save_feed'},'save'),
                    (r'댓글',{'write_comment'},'comment'),(r'참여',{'join_room'},'participation'),
                    (r'작성|남긴|글을 남',{'write_post','write_comment'},'authored')]
            for pattern,allowed,label in checks:
                # Adjective 좋아요 alone is not an action claim.
                if label=='like':pattern=r'좋아요(?:를|로|한|하신|하셨|했|\s*(?:누|눌|표시))'
                if re.search(pattern,text) and not actions.intersection(allowed):errors.append(f'{prefix}: cited sources do not support {label} action')
            if i==0 and not re.search(r'좋아요|저장|댓글|참여|작성|남긴|글을 남',text):
                errors.append(f'{prefix}: name the observed action')
            if re.search(r'읽었|읽은|완독|감동받|몰입했|몰입 경험|감상했|생각해봤|공감했',text) and not any(c['text_author']=='user' for c in activities):
                errors.append(f'{prefix}: other authors experiences cannot be attributed to this user')
            if re.search(r'(?:다요|읽요|있요|왔요|맞요|잇요|알요|배요|수요|볼요|탐요)$|돼요로 해요',text):
                errors.append(f'{prefix}: unnatural Korean ending')
        pids=s.get('path_ids')
        if not isinstance(pids,list) or not all(isinstance(x,str) for x in pids):
            errors.append(f'{prefix}: invalid path IDs');continue
        if set(pids)-selected:errors.append(f'{prefix}: sentence path must be selected')
        activity_ids={c['evidence_id'] for c in activities}
        for pid in pids:
            if pid not in paths or not activity_ids.intersection(paths[pid].get('evidence_ids',[])):
                errors.append(f'{prefix}: path must connect a cited activity')
    return errors



def has_profile(payload):
    profile=payload.get('user_profile') or {}
    return bool(str(payload.get('user_profile_text') or '').strip() or
                isinstance(profile,dict) and (profile.get('interests') or profile.get('preferences')))


def has_book_info(payload):
    book=payload.get('book') or {}
    return bool(book.get('title') or book.get('description') or payload.get('book_metadata'))


def generate_only(client, options, payload, previous=None):
    """Record actual code execution, not LLM-declared explanation categories."""
    import recommendation_reasons_lib as rl
    initial=generation_route(payload);route=initial
    steps=[];transitions=[];raw=result=usage=None
    code_labels={
        'model_reported_no_connection':'모델이 연결 없음으로 응답하여 다음 생성 단계로 전환',
        'empty_generation':'빈 생성 결과로 다음 단계로 전환',
        'missing_profile':'사용자 프로필이 없어 프로필 단계를 건너뜀',
        'missing_book_info':'책 정보가 없어 기본 안내 사용',
        'empty_book_info':'책 안내 생성 결과가 비어 기본 문구로 대체'}

    def switch(source,target,cause):
        transitions.append(dict(from_route=source,to_route=target,cause=cause))

    def finish(value,final_route,method,errors=None):
        value=copy.deepcopy(value or {})
        source={'profile_book':'content'}.get(final_route,final_route) if final_route else ''
        value.update(initial_source=payload.get('available_source',''),initial_route=initial,
            final_route=final_route or '',generation_method=method,
            pipeline_status='failed' if errors else 'complete',
            pipeline_path=' -> '.join(step['route'] for step in steps),
            pipeline_trace=[{k:v for k,v in step.items() if k not in ('raw_response','usage','llm_fallback_reason')} for step in steps],fallback_events=copy.deepcopy(transitions),
            fallback_codes=[e['cause'] for e in transitions],used_fallback=bool(transitions),
            llm_call_count=sum(step.get('kind')=='llm' for step in steps),
            generation_route=initial,reason_source=source,explanation_type=source,
            personalized=source in ('both','path','content'),
            fallback_reason='; '.join(code_labels[e['cause']] for e in transitions))
        return raw,value,usage,errors or [],steps

    if not has_book_info(payload):
        switch(initial,'default','missing_book_info')
        steps.append(dict(route='default',kind='template',status='generated'))
        return finish(fallback_result(payload),'default','template')
    while True:
        if route=='profile_book' and not has_profile(payload):
            steps.append(dict(route=route,kind='skip',status='skipped',cause='missing_profile'))
            switch(route,'book_info','missing_profile');route='book_info'
        entry=dict(route=route,kind='llm',status='started');steps.append(entry)
        try:
            data=generation_payload(payload,route)
            data['fallback_context']='; '.join(code_labels[e['cause']] for e in transitions)
            response=client.chat.completions.create(model=options['llm_model'],temperature=0,
                response_format=response_schema(payload,route),messages=[
                    dict(role='system',content=rl.prompt_for(route)),
                    dict(role='user',content=json.dumps(data,ensure_ascii=False))])
            raw=response.choices[0].message.content
            usage=response.usage.model_dump() if response.usage else None
            entry.update(raw_response=raw,usage=usage)
            if response.choices[0].finish_reason!='stop':
                entry.update(status='incomplete',finish_reason=response.choices[0].finish_reason)
                return finish(None,None,'failed',['Generation incomplete'])
            parsed=json.loads(raw)
            result=rl.canonical_result(parsed,payload)
            # Store the model's self-report separately; it never supplies final_route/type.
            result['llm_reason_source']=parsed.get('reason_source','')
            entry['llm_reason_source']=parsed.get('reason_source','')
            bullets=result.get('reason_bullets',[])
            usable=bool(bullets) and all(isinstance(t,str) and t.strip() for t in bullets)
            connected=parsed.get('connection_found',usable and parsed.get('reason_source')!='insufficient')
            entry.update(llm_connection_found=connected,llm_fallback_reason=parsed.get('fallback_reason',''))
            if route=='book_info':
                if not usable:
                    entry['status']='empty_output';switch(route,'book_info','empty_book_info')
                    steps.append(dict(route='book_info',kind='template',status='generated'))
                    return finish(fallback_result(payload),'book_info','template')
                entry['status']='generated'
                return finish(result,route,'llm')
            if connected and usable:
                entry['status']='generated'
                return finish(result,route,'llm')
            cause='model_reported_no_connection' if not connected else 'empty_generation'
            entry.update(status='no_connection' if not connected else 'empty_output',cause=cause)
            next_route='profile_book' if route in ('both','path') else 'book_info'
            switch(route,next_route,cause);route=next_route
        except Exception as error:
            entry.update(status='error',error=type(error).__name__)
            return finish(None,None,'failed',[f'Generation or JSON error: {type(error).__name__}'])


def fallback_result(payload, why='No personal connection available'):
    """No LLM/semantic validation: handle empty output with neutral catalog copy."""
    import recommendation_reasons_lib as rl
    book=payload.get('book',{});metadata=payload.get('book_metadata',{})
    description=str(book.get('description') or '').strip()
    if description or metadata or book.get('title'):
        label='book_info'
        sentences=[('book_overview',f"{book.get('title') or '추천 도서'}을 소개해드려요"),
            ('book_features',description.split('\n')[0] if description else
             f"{metadata['author_name']} 작가의 책이에요" if metadata.get('author_name') else '책 상세 정보에서 내용을 살펴볼 수 있어요'),
            ('reading_suggestion','소개와 목차를 살펴보고 읽을지 정해봐요')]
    else:
        label='default'
        sentences=[('neutral_notice','추천 목록에 포함된 도서를 안내해드려요'),
            ('detail_guidance','자세한 내용은 책 상세 정보에서 확인해요'),
            ('reading_suggestion','내용을 살펴보고 읽을 책을 선택해보세요')]
    raw=dict(reason_source=label,fallback_reason=why,reasons=[dict(role=r,text=t,citations=[],path_ids=[]) for r,t in sentences])
    return rl.canonical_result(raw,payload)
