"""Bounded concurrent profile generation using the same prompts and validators as stage 7."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import importlib
import os
from pathlib import Path
from threading import local

from dotenv import load_dotenv
import contents_lib as cl


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config',nargs='?',default='contents_config.json')
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--retry-failed',action='store_true')
    args=parser.parse_args()
    if not 1<=args.workers<=8:parser.error('workers must be between 1 and 8')
    load_dotenv(Path(__file__).resolve().parent/'.env',override=False)
    config=cl.read_json(args.config);settings=config['contents'];out=Path(settings['output_dir'])
    requests=list({r['profile_key']:r for r in cl.load_requests(config)}.values())
    generator=importlib.import_module('7_generate_user_profiles')
    state=local()
    def process(request):
        key=request['profile_key'];path=out/'profiles'/f'{key}.json';failure=out/'failed_profiles'/f'{key}.json'
        if path.exists() and not cl.profile_errors(cl.read_json(path).get('profile'),request['evidence']):return 'cached'
        previous=cl.read_json(failure) if failure.exists() else None
        if args.retry_failed and (not previous or previous.get('status')!='failed'):return 'skipped'
        if previous and previous.get('status')=='failed' and not args.retry_failed:return 'skipped'
        if not request['evidence']:
            profile=dict(schema_version='structured_v2',interests=[],preferences=[],negative_preferences=[])
            generator.save_success(out,request,dict(profile_key=key,profile=profile));return 'success'
        if not os.getenv('OPENAI_API_KEY'):raise RuntimeError('OPENAI_API_KEY not configured')
        if not getattr(state,'client',None):
            from openai import OpenAI
            state.client=OpenAI(max_retries=0,timeout=180)
        try:
            return 'success' if generator.generate_one(state.client,settings,request,out,previous if args.retry_failed else None) else 'failed'
        except Exception as error:
            generator.record_failure(out,request,None,None,[f'API error: {type(error).__name__}'],settings['llm_model'],None,previous)
            return 'failed'
    counts={}
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(process,r) for r in requests]
        for future in as_completed(futures):
            status=future.result();counts[status]=counts.get(status,0)+1
    print('Batch result:',counts,flush=True)


if __name__=='__main__':main()
