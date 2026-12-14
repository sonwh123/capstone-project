"""Export hybrid Top-N books with titles, descriptions and natural-language profiles."""
import argparse
import csv
import json
import math
from pathlib import Path


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def read_rows(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def build_rows(config, requests, scores, evaluation, top_n=3):
    source = Path(config['contents']['output_dir'])
    books = {}
    for book in read_rows(Path(config['contents']['raw_text_dir']) / 'books.csv'):
        key = config['id_prefixes']['book'] + book['book_id']
        if key in books:
            raise ValueError(f'Duplicate book: {key}')
        books[key] = book
    users = {config['id_prefixes']['user'] + r['user_id']: r
             for r in read_rows(Path(config['dataset_dir']) / 'users.csv')}
    request_map = {(r['stage'], r['user_id']): r for r in requests}
    eligible = {(r['stage'], r['user_id']) for r in evaluation['per_label']}
    slots = {}
    for score in scores:
        key = (score['stage'], score['user_id'])
        rank = int(score['rank'])
        if key not in eligible or rank > top_n:
            continue
        if rank < 1 or not math.isfinite(float(score['hybrid_score'])):
            raise ValueError(f'Invalid hybrid recommendation: {key}')
        if rank in slots.setdefault(key, {}):
            raise ValueError(f'Duplicate rank: {key}, {rank}')
        if score['book_id'] not in books:
            raise ValueError(f"Missing book text: {score['book_id']}")
        slots[key][rank] = score
    rows = []
    for key in sorted(eligible):
        request = request_map[key]
        profile = read_json(source / 'profiles' / f"{request['profile_key']}.json")['profile']
        text = '\n'.join(item['text'].strip() for field in ('interests', 'preferences')
                         for item in profile[field])
        row = dict(stage=key[0], user_id=key[1], user_alias=users.get(key[1], {}).get('alias', ''),
                   profile_as_of=request['cutoff'], user_profile=text,
                   negative_preferences='\n'.join(item['text'] for item in profile['negative_preferences']),
                   no_profile=not bool(text))
        ranked = slots.get(key, {})
        if sorted(ranked) != list(range(1, len(ranked)+1)):
            raise ValueError(f'Nonconsecutive recommendation ranks: {key}')
        for rank in range(1, top_n+1):
            score = ranked.get(rank, {})
            book = books.get(score.get('book_id'), {})
            for field in ('book_id', 'title', 'author_name', 'publisher', 'description',
                          'ppr_score', 'content_score', 'ppr_normalized', 'content_normalized',
                          'hybrid_score', 'score_100', 'score_scale_min', 'score_scale_max', 'score_scale_count', 'score_scale_method', 'effective_ppr_weight', 'in_ppr_candidates', 'in_content_candidates'):
                row[f'top{rank}_{field}'] = score.get(field, book.get(field, ''))
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('config', nargs='?', default='hybrid_config.json')
    parser.add_argument('--stage', choices=['val', 'test', 'all'], default='test')
    parser.add_argument('--top-n', type=int, default=3)
    args = parser.parse_args()
    settings = read_json(args.config)
    config = read_json(settings['contents_config'])
    out = Path(settings['output_dir'])
    source = Path(config['contents']['output_dir'])
    if not 1 <= args.top_n <= settings['top_n']:
        raise ValueError('top-n must be between 1 and configured top_n')
    if read_json(source / 'manifest.json')['config'] != config:
        raise ValueError('Contents inputs changed; regenerate evaluation')
    tag = args.stage
    if tag != 'all' and not all((out / f'{name}_{tag}.{ext}').exists()
                               for name, ext in [('recommendations', 'csv'), ('evaluation', 'json')]):
        tag = 'all'
    evaluation = read_json(out / f'evaluation_{tag}.json')
    if evaluation['settings'] != settings:
        raise ValueError('Hybrid settings changed; rerun stage 11')
    if args.stage != 'all':
        evaluation['per_label'] = [r for r in evaluation['per_label'] if r['stage'] == args.stage]
    rows = build_rows(config, read_json(source / 'requests.json'),
                      read_rows(out / f'recommendations_{tag}.csv'), evaluation, args.top_n)
    if not rows:
        raise ValueError('No evaluated users for requested stage')
    destination = out / f'hybrid_top{args.top_n}_profiles_{args.stage}.csv'
    temp = destination.with_suffix('.csv.tmp')
    with temp.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(destination)
    print(f'Exported {len(rows)} users -> {destination}')


if __name__ == '__main__':
    main()
