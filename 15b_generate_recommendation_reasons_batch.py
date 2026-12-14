"""Bounded concurrent reason generation; same evidence and validators as stage 15."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import importlib
import json
import os
from pathlib import Path
from threading import local

from dotenv import load_dotenv
import contents_lib as cl
import recommendation_reasons_lib as rl


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',nargs='?',default='recommendation_reasons_config.json')
    parser.add_argument('--stage',choices=['test','val'],default='test')
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--retry-failed',action='store_true')
    parser.add_argument('--limit',type=int)
    args=parser.parse_args(argv)
    if not 1<=args.workers<=8:parser.error('workers must be between 1 and 8')
    options=cl.read_json(args.config);out=Path(options['output_dir'])
    prepared=cl.read_json(out/f'evidence_{args.stage}.json')
    if prepared['options']!=options:raise ValueError('Config changed; rerun stage 14')
    load_dotenv(Path(__file__).resolve().parent/'.env',override=False)
    tasks=[]
    for request in prepared['requests']:
        key,payload=request['key'],request['payload']
        if key!=rl.request_key(payload,options['llm_model']):
            raise ValueError('Prompt changed; rerun stage 14')
        success=out/'reasons'/f'{key}.json';failure=out/'failed_reasons'/f'{key}.json'
        if success.exists():
            continue
        previous=cl.read_json(failure) if failure.exists() else None
        if args.retry_failed and previous is None:continue
        if previous and not args.retry_failed:continue
        if args.limit is None or len(tasks)<args.limit:tasks.append((request,previous))
    if tasks and not os.getenv('OPENAI_API_KEY'):raise RuntimeError('OPENAI_API_KEY not configured')
    state=local()
    def process(task):
        request,previous=task;key,payload=request['key'],request['payload']
        if not getattr(state,'client',None):
            from openai import OpenAI
            state.client=OpenAI(max_retries=0,timeout=90)
        from sentence_grounding import generate_only
        raw,result,usage,errors,audit=generate_only(state.client,options,payload,previous)
        failure=out/'failed_reasons'/f'{key}.json'
        if errors:
            attempts=list((previous or {}).get('attempts',[]));attempts.append(dict(raw_response=raw,result=result,errors=errors,usage=usage,generation_steps=audit))
            cl.write_json(failure,dict(key=key,status='failed',raw_response=raw,errors=errors,attempts=attempts))
            print(f'Failed {payload["user_id"]} top{payload["rank"]}: {errors}',flush=True);return 'failed'
        cl.write_json(out/'reasons'/f'{key}.json',dict(key=key,result=result,model=options['llm_model'],usage=usage,generation_steps=audit))
        if previous:previous['status']='resolved';cl.write_json(failure,previous)
        print(f'Generated {payload["user_id"]} top{payload["rank"]}: {result["reason_source"]}',flush=True);return 'complete'
    counts={}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for future in as_completed([pool.submit(process,t) for t in tasks]):
            status=future.result();counts[status]=counts.get(status,0)+1
    importlib.import_module('15_generate_recommendation_reasons').export_csv(out,args.stage,prepared['requests'])
    print('Recommendation attempts=',len(tasks),'results=',counts,flush=True)


if __name__=='__main__':main()
