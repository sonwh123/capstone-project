"""Add display-only 0..100 scores without changing existing recommendations/reasons.

Scale existing RRF scores by the theoretical maximum; no graph recomputation.
No training, LLM, embeddings, label-based tuning, or metric recomputation.
"""
import argparse
import csv
import hashlib
from pathlib import Path

import contents_lib as cl
from hybrid_lib import rrf_score_100


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('config',nargs='?',default='recommendation_reasons_config.json')
    ap.add_argument('--stage',choices=['val','test'],default='test')
    args=ap.parse_args()
    reasons_config=cl.read_json(args.config);settings=cl.read_json(reasons_config['experiment_config'])
    if settings.get('mode')!='rrf':raise ValueError('This export preserves an existing RRF experiment')
    config=cl.read_json(settings['contents_config']);out=Path(reasons_config['output_dir'])
    experiment=Path(settings['output_dir']);source=Path(config['contents']['output_dir'])
    evaluation=cl.read_json(experiment/'evaluation_all.json')
    if evaluation['settings']!=settings:raise ValueError('Experiment settings changed')
    weights_path=Path(settings['ppr_weights'])
    if evaluation['weights_sha256']!=hashlib.sha256(weights_path.read_bytes()).hexdigest():raise ValueError('Weights changed')
    manifest=cl.read_json(source/'manifest.json')
    if manifest['config']!=config:raise ValueError('Content inputs changed')
    cards=cl.read_csv(out/f'top3_reasons_cards_{args.stage}.csv')
    card_map={r['user_id']:r for r in cards.to_dict('records')}
    original=cl.read_csv(experiment/'recommendations_all.csv')
    original=original[original.stage==args.stage]
    rows=[];api=[]
    for user,group in original.groupby('user_id',sort=True):
        if user not in card_map:raise ValueError(f'Missing generated reasons: {user}')
        top=group.assign(_rank=group['rank'].astype(int)).sort_values('_rank').head(3)
        recommendations=[]
        for r in top.to_dict('records'):
            rank=int(r['rank']);card=card_map[user]
            if not card[f'top{rank}_reason'].strip():raise ValueError(f'Missing reason for {user} rank {rank}')
            lines=[line.removeprefix('- ').strip() for line in card[f'top{rank}_reason'].splitlines() if line.strip()]
            prefix=config['id_prefixes']['book'];book_id=r['book_id']
            if not book_id.startswith(prefix):raise ValueError('Unexpected book ID prefix')
            public=dict(book_id=book_id[len(prefix):],score=round(rrf_score_100(float(r['hybrid_score']),settings.get('rrf_c',60)),2),reasons=lines)
            recommendations.append(public)
            rows.append(dict(user_id=user,rank=rank,book_id=public['book_id'],title=card[f'top{rank}_title'],
                score=public['score'],reason=card[f'top{rank}_reason'],method=card.get(f'top{rank}_method','')))
        api.append(dict(user_id=user,recommendations=recommendations))
    destination=out/f'top3_scores_100_{args.stage}.csv';tmp=destination.with_suffix('.csv.tmp')
    with tmp.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    tmp.replace(destination)
    cl.write_json(out/f'recommendations_100_{args.stage}.json',api)
    cl.write_json(out/f'score_scaling_{args.stage}.json',dict(method='rrf_theoretical_max',
        formula='100 * RRF * (rrf_c + 1)',rrf_c=settings.get('rrf_c',60),
        original_recommendation_sha256=hashlib.sha256((experiment/'recommendations_all.csv').read_bytes()).hexdigest(),
        users=len(api),books=len(rows),ranking_unchanged=True))
    print(f'Exported {len(api)} users / {len(rows)} books -> {destination}')
    for r in rows:
        if r['user_id']=='u87':print(r['rank'],r['title'],r['score'])


if __name__=='__main__':main()
