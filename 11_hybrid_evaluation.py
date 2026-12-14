"""PPR top30 union content top10, weighted fusion and matched-cohort evaluation."""
import argparse
import csv
import hashlib
from pathlib import Path

import numpy as np
import contents_lib as cl
import graph_lib as gl
from hybrid_lib import combine


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', nargs='?', default='hybrid_config.json')
    parser.add_argument('--stage', choices=['val', 'test', 'all'], default='all')
    args = parser.parse_args()
    settings = cl.read_json(args.config)
    config = gl.load_config(settings['contents_config'])
    source = Path(config['contents']['output_dir'])
    manifest = cl.read_json(source / 'manifest.json')
    if manifest['config'] != config:
        raise ValueError('Contents config changed; rerun stages 6-8')
    if settings['top_n'] < 10:
        raise ValueError('top_n must be at least 10 for metrics @10')
    meta = cl.read_json(source / 'embedding_manifest.json')
    book_path = Path(config['contents']['book_embeddings'])
    if (meta['embedding_model'] != config['contents']['embedding_model'] or
            meta['book_embeddings_sha256'] != hashlib.sha256(book_path.read_bytes()).hexdigest()):
        raise ValueError('Embedding inputs changed; rerun stage 8')
    with np.load(source / 'user_profiles.npz', allow_pickle=False) as data:
        vectors = dict(zip(data['profile_key'].tolist(), data['embedding']))
    with np.load(book_path, allow_pickle=False) as data:
        ids = [config['id_prefixes']['book'] + str(x) for x in data['book_id']]
        books = cl.normalized(data['embedding'])
    catalog = set(manifest['catalog'])
    if len(ids) != len(set(ids)) or not catalog.issubset(ids):
        raise ValueError('Invalid book embedding catalog')
    weights = cl.read_json(settings['ppr_weights'])
    requests = cl.load_requests(config)
    output = Path(settings['output_dir'])
    output.mkdir(parents=True, exist_ok=True)
    results, score_rows, recommendations, summaries = [], [], [], []
    for stage in (['val', 'test'] if args.stage == 'all' else [args.stage]):
        arrays = gl.load_relation_arrays(config, config['split_dir'], 'b_tr' if stage == 'val' else 'b_t')
        engine = gl.RecommendationEngine(gl.build_graph(config, arrays, weights), settings['ppr_alpha'])
        for request in requests:
            if request['stage'] != stage or not request['ppr_eligible']:
                continue
            user, key = request['user_id'], request['profile_key']
            eligible = catalog - set(request['seen'])
            ppr = {b: float(s) for b, s in engine.generate_ppr(user, settings['ppr_alpha']) if b in eligible}
            profile = cl.read_json(source / 'profiles' / f'{key}.json')['profile']
            text = cl.profile_text(profile, request['evidence'])
            content = {}
            if text:
                if meta['profile_text_hashes'].get(key) != cl.digest(text) or key not in vectors:
                    raise ValueError('Profile changed or embedding missing; rerun stage 8')
                scores = books @ cl.normalized(np.asarray([vectors[key]]))[0]
                content = {b: float(s) for b, s in zip(ids, scores) if b in eligible}
            ranked = combine(ppr, content, eligible, settings['ppr_candidates'],
                             settings['content_candidates'], settings['ppr_weight'],
                             settings.get('normalization', 'minmax'),
                             settings.get('mode', 'union'), settings.get('rrf_c', 60))
            for rank, row in enumerate(ranked, 1):
                full = dict(stage=stage, user_id=user, rank=rank, **row)
                score_rows.append(full)
                if rank <= settings['top_n']:
                    recommendations.append(full)
            positions = {r['book_id']: i for i, r in enumerate(ranked, 1)}
            baseline = {b: i for i, b in enumerate(sorted(ppr, key=lambda b: (-ppr[b], b)), 1)}
            for target in request['targets']:
                row = dict(stage=stage, user_id=user, target=target, rank=positions.get(target),
                           ppr_rank=baseline.get(target), no_profile=not bool(text),
                           target_in_candidates=target in positions)
                results.append(row)
        rows = [r for r in results if r['stage'] == stage]
        for method, field in [('hybrid', 'rank'), ('ppr', 'ppr_rank')]:
            summary = dict(stage=stage, method=method, n=len(rows), no_profile=sum(r['no_profile'] for r in rows),
                           union_candidate_recall=sum(r['target_in_candidates'] for r in rows)/len(rows) if rows else None)
            for k in (3, 5, 10):
                summary[f'MRR@{k}'] = float(np.mean([1/r[field] if r[field] and r[field] <= k else 0 for r in rows])) if rows else None
                summary[f'HR@{k}'] = float(np.mean([bool(r[field] and r[field] <= k) for r in rows])) if rows else None
            summaries.append(summary)
            print(summary)
    for name, rows in [('candidate_scores', score_rows), ('recommendations', recommendations)]:
        path = output / f'{name}_{args.stage}.csv'
        with path.open('w', encoding='utf-8-sig', newline='') as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
    cl.write_json(output / f'evaluation_{args.stage}.json', dict(settings=settings,
                  weights_sha256=hashlib.sha256(Path(settings['ppr_weights']).read_bytes()).hexdigest(),
                  summary=summaries, per_label=results))


if __name__ == '__main__':
    main()
