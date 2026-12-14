"""Generate and save grounded reasons without quality review; API/JSON failures can be retried.

All evidence types use generation, including profile/book fallback. Run stage 14 first.
"""
import argparse
import csv
import json
import os
from pathlib import Path

import contents_lib as cl
import recommendation_reasons_lib as rl


def export_csv(output, stage, prepared):
    grouped={}
    pipeline_rows=[]
    for request in prepared:
        key,payload=request['key'],request['payload']
        row=grouped.setdefault(payload['user_id'],dict(user_id=payload['user_id'],stage=stage))
        success=output/'reasons'/f'{key}.json'
        failure=output/'failed_reasons'/f'{key}.json'
        saved=cl.read_json(success) if success.exists() else None
        failed=cl.read_json(failure) if not saved and failure.exists() else {}
        last_attempt=failed.get('attempts',[{}])[-1] if failed.get('attempts') else {}
        result=saved['result'] if saved else last_attempt.get('result') or {}
        steps=(saved or {}).get('generation_steps',last_attempt.get('generation_steps',[]))
        rank=payload['rank']
        fields=dict(title=payload['book']['title'],description=payload['book']['description'],
                    reason=result.get('reason',''),reason_source=result.get('reason_source',''),
                    status='complete' if saved else 'failed' if failure.exists() else 'pending',
                    available_source=payload['available_source'],
                    explanation_type=result.get('explanation_type',result.get('reason_source','')),
                    personalized=result.get('personalized',''),fallback_reason=result.get('fallback_reason',''),
                    generation_route=result.get('generation_route',''),
                    initial_source=result.get('initial_source',payload.get('available_source','')),
                    initial_route=result.get('initial_route',''),final_route=result.get('final_route',''),
                    pipeline_path=result.get('pipeline_path',''),generation_method=result.get('generation_method',''),
                    used_fallback=result.get('used_fallback',''),llm_call_count=result.get('llm_call_count',''),
                    fallback_codes=json.dumps(result.get('fallback_codes',[]),ensure_ascii=False),
                    fallback_events=json.dumps(result.get('fallback_events',[]),ensure_ascii=False),
                    llm_reason_source=result.get('llm_reason_source',''),
                    path_ids=json.dumps(result.get('path_ids',[]),ensure_ascii=False),
                    evidence_ids=json.dumps(result.get('evidence_ids',[]),ensure_ascii=False),
                    book_quote=result.get('book_quote',''),
                    candidate_paths=json.dumps(payload['paths'],ensure_ascii=False),
                    path_reviews=json.dumps(result.get('path_reviews',[]),ensure_ascii=False),
                    sentence_reasons=json.dumps(result.get('reasons',[]),ensure_ascii=False),
                    validation_warnings=json.dumps(result.get('validation_warnings',[]),ensure_ascii=False),
                    validation_audit=json.dumps((saved or {}).get('validation_audit',[]),ensure_ascii=False),
                    generation_steps=json.dumps(steps,ensure_ascii=False))
        pipeline_rows.append(dict(user_id=payload['user_id'],rank=rank,book_id=payload.get('book_id',''),
            title=payload['book']['title'],status=fields['status'],
            initial_source=fields['initial_source'],initial_route=fields['initial_route'],
            final_route=fields['final_route'],pipeline_path=fields['pipeline_path'],
            generation_method=fields['generation_method'],used_fallback=fields['used_fallback'],
            llm_call_count=fields['llm_call_count'],fallback_codes=fields['fallback_codes'],
            fallback_reason=fields['fallback_reason'],fallback_events=fields['fallback_events'],
            errors=json.dumps(failed.get('errors',[]),ensure_ascii=False)))
        for index in range(1,4):
            bullets=result.get('reason_bullets',[])
            fields[f'reason_{index}']=bullets[index-1] if index<=len(bullets) else ''
        for field,value in fields.items():row[f'top{rank}_{field}']=value
    destination=output/f'top3_reasons_{stage}.csv'
    fields=['user_id','stage']+sorted({field for row in grouped.values() for field in row if field not in ('user_id','stage')})
    temporary=destination.with_suffix('.csv.tmp')
    with temporary.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(grouped.values())
    temporary.replace(destination)
    print(f'Exported {len(grouped)} users -> {destination}')
    # One user per row; each book has title, all reason bullets in one cell, and code-recorded method.
    card_fields=['user_id']+[f'top{rank}_{field}' for rank in (1,2,3) for field in ('title','reason','method')]
    card_rows=[]
    for row in grouped.values():
        card=dict(user_id=row['user_id'])
        for rank in (1,2,3):
            prefix=f'top{rank}_'
            status=row.get(prefix+'status','pending')
            method=row.get(prefix+'final_route','')
            if not method:
                method='failed' if status=='failed' else 'pending' if status=='pending' else 'unrecorded'
            card.update({prefix+'title':row.get(prefix+'title',''),
                         prefix+'reason':row.get(prefix+'reason',''),prefix+'method':method})
        card_rows.append(card)
    card_path=output/f'top3_reasons_cards_{stage}.csv'
    temporary=card_path.with_suffix('.csv.tmp')
    with temporary.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=card_fields)
        writer.writeheader();writer.writerows(card_rows)
    temporary.replace(card_path)
    print(f'Card copy -> {card_path}')
    log_path=output/f'generation_log_{stage}.csv'
    temporary=log_path.with_suffix('.csv.tmp')
    with temporary.open('w',encoding='utf-8-sig',newline='') as f:
        fields=list(pipeline_rows[0]) if pipeline_rows else ['user_id','rank','final_route','pipeline_path']
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(pipeline_rows)
    temporary.replace(log_path)
    print(f'Pipeline execution log -> {log_path}')



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',nargs='?',default='recommendation_reasons_config.json')
    parser.add_argument('--stage',choices=['test','val'],default='test')
    parser.add_argument('--limit',type=int,help='Maximum recommendation pairs; fallback tasks can add generation calls, without review/repair')
    parser.add_argument('--retry-failed',action='store_true')
    parser.add_argument('--export-only',action='store_true',help='No API calls; export current cache and pending/failed states')
    args=parser.parse_args()
    if args.limit is not None and args.limit<0:parser.error('--limit must be nonnegative')
    options=cl.read_json(args.config)
    if options.get('workers',1)>1 and not args.export_only:
        import importlib
        forwarded=[args.config,'--stage',args.stage,'--workers',str(options['workers'])]
        if args.retry_failed:forwarded.append('--retry-failed')
        if args.limit is not None:forwarded.extend(['--limit',str(args.limit)])
        return importlib.import_module('15b_generate_recommendation_reasons_batch').main(forwarded)
    output=Path(options['output_dir'])
    prepared=cl.read_json(output/f'evidence_{args.stage}.json')
    if prepared['options']!=options:raise ValueError('Reason configuration changed; rerun stage 14')
    for request in prepared['requests']:
        expected=rl.request_key(request['payload'],options['llm_model'])
        if expected != request['key']:
            raise ValueError('Reason prompt changed; rerun stage 14 first')
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent/'.env',override=False)
    client=None
    attempted=completed=failed=0
    for request in prepared['requests']:
        key,payload=request['key'],request['payload']
        success=output/'reasons'/f'{key}.json'
        failure=output/'failed_reasons'/f'{key}.json'
        if success.exists():
            continue
        if args.export_only:continue
        previous=cl.read_json(failure) if failure.exists() else None
        if args.retry_failed and previous is None:continue
        if previous is not None and not args.retry_failed:continue
        if args.limit is not None and attempted>=args.limit:continue
        if client is None:
            if not os.getenv('OPENAI_API_KEY'):raise SystemExit('프로젝트 .env에 OPENAI_API_KEY를 설정하세요.')
            from openai import OpenAI
            client=OpenAI(max_retries=0,timeout=90)
        attempted+=1
        from sentence_grounding import generate_only
        raw,result,usage,errors,audit=generate_only(client,options,payload,previous)
        if errors:
            attempts=list((previous or {}).get('attempts',[]))
            attempts.append(dict(raw_response=raw,result=result,errors=errors,usage=usage,generation_steps=audit))
            cl.write_json(failure,dict(key=key,status='failed',raw_response=raw,errors=errors,attempts=attempts))
            failed+=1
            print(f'Failed {payload["user_id"]} top{payload["rank"]}: {errors}',flush=True)
        else:
            cl.write_json(success,dict(key=key,result=result,model=options['llm_model'],usage=usage,generation_steps=audit))
            if previous:
                previous['status']='resolved';cl.write_json(failure,previous)
            completed+=1
            print(f'Generated {payload["user_id"]} top{payload["rank"]}: {result["reason_source"]}',flush=True)
    export_csv(output,args.stage,prepared['requests'])
    print(f'Recommendation attempts={attempted}, completed={completed}, failed={failed}')


if __name__=='__main__':main()
