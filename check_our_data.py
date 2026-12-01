"""
Self-check on a tiny synthetic THIP DB: python check_our_data.py
Runs prepare_our_data.py, then split + one PPR recommendation for both configs.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

import graph_lib

tmp = tempfile.mkdtemp()
raw, out = os.path.join(tmp, 'raw'), os.path.join(tmp, 'out')
os.makedirs(raw)
T = lambda i: f'2026-01-{i:02d} 00:00:00'


def save(name, rows, cols):
    pd.DataFrame(rows, columns=cols).to_csv(os.path.join(raw, name + '.csv'), index=False)


save('users', [(u, ['ARTIST', 'WRITER', 'SCIENTIST'][u % 3], 'ACTIVE') for u in range(1, 9)], ['user_id', 'alias', 'status'])
save('followings', [(1, 2, T(1), 'active'), (2, 3, T(2), 'active'), (8, 1, T(3), 'inactive')], ['user_id', 'following_user_id', 'created_at', 'status'])
save('books', [(b, 'A%d^B%d' % (b, b % 2), 'pub%d' % (b % 3), 'ACTIVE') for b in range(1, 9)], ['book_id', 'author_name', 'publisher', 'status'])
save('rooms', [(1, 3, T(1), 'active'), (2, 5, T(1), 'expired')], ['room_id', 'book_id', 'created_at', 'status'])
# (room 2, user 3) joins on day 9, after user 3's last save: only row of that user in this file, so the old fallback leaked it into train
save('room_participants', [(1, 1, T(2), 'active', 50.0), (2, 2, T(2), 'active', None), (1, 8, T(2), 'active', 0.0), (2, 3, T(9), 'active', 10.0)],
     ['room_id', 'user_id', 'created_at', 'status', 'user_percentage'])
save('posts', [(1, 1, 4.0, None, T(3)), (2, 2, 5.0, None, T(3)), (3, 3, None, 1.0, T(3)), (4, 8, 7.0, None, T(3)), (5, 7, None, None, T(3))],
     ['post_id', 'user_id', 'book_id', 'room_id', 'created_at'])
save('comments', [(1, 1, 2, 'FEED', T(4)), (2, 3, 3, 'RECORD', T(4))], ['comment_id', 'post_id', 'user_id', 'post_type', 'created_at'])
save('post_likes', [(2, 1, T(4)), (3, 2, T(5))], ['user_id', 'post_id', 'created_at'])
save('saved_feeds', [(1, 2, T(5))], ['user_id', 'post_id', 'created_at'])
# users 1-3 have 3+ saves (test + val labels); (1, book 3) was first reached via room 1 on day 2
save('saved_books', [(u, b, T(6 + k), 'active') for u in (1, 2, 3) for k, b in enumerate((1 + u, 3, 8))] + [(4, 6, T(6), 'inactive')],
     ['user_id', 'book_id', 'created_at', 'status'])

subprocess.run([sys.executable, 'prepare_our_data.py', raw, out], check=True, stdout=subprocess.DEVNULL)
rd = lambda n: pd.read_csv(os.path.join(out, n))

assert 4 not in set(rd('saved_books.csv').user_id), 'inactive save kept'
assert set(rd('comments.csv').comment_id) == {1}, 'non-FEED comment kept'
assert set(rd('book_author.csv').author) >= {'A1', 'B1', 'B0'} and not rd('book_author.csv').author.str.contains(r'\^').any()
assert len(rd('post_book.csv')) == 3 and len(rd('post_room.csv')) == 1, 'nullable FKs not split'
ub = rd('user_book.csv')
assert not ub.duplicated(['user_id', 'book_id']).any()
assert ub[(ub.user_id == 1) & (ub.book_id == 3)].created_at.item() == T(2), 'earliest channel not kept'
assert ub[(ub.user_id == 2) & (ub.book_id == 4)].created_at.item() == T(4), 'likes channel missing'  # user 2 liked post 1 (book 4) on day 4
assert rd('room_participants.csv').progress.between(0.1, 1).all()

for cfg_name in ('our_data_config.json', 'our_data_union_config.json'):
    cfg = graph_lib.load_config(cfg_name)
    cfg.update(dataset_dir=out, split_dir=os.path.join(tmp, cfg_name))
    graph_lib.prepare_and_split(cfg)
    stage = lambda s: graph_lib.load_relation_arrays(cfg, cfg['split_dir'], s)
    assert not any('nan' in str(x).lower() for arr in stage('b_tr').values() for x in arr.ravel()), 'nan id in graph'
    kept = {a[1] for a in stage('b_tr')['user_post']}
    room_edges = lambda d: {tuple(a[:2]) for a in graph_lib.load_relation_arrays(cfg, d, 'b_tr')['user_room']}
    assert ('r2', 'u3') not in room_edges(cfg['split_dir']), 'post-cutoff row leaked into train (strict_time_split)'
    cfg['strict_time_split'] = False
    graph_lib.prepare_and_split(cfg, split_dir=cfg['split_dir'] + '_loose')
    assert ('r2', 'u3') in room_edges(cfg['split_dir'] + '_loose'), 'strict_time_split has no effect'
    cfg['keep_unlabeled_users'] = False
    graph_lib.prepare_and_split(cfg, split_dir=cfg['split_dir'] + '_drop')
    dropped = {a[1] for a in graph_lib.load_relation_arrays(cfg, cfg['split_dir'] + '_drop', 'b_tr')['user_post']}
    assert 'u7' in kept and 'u7' not in dropped, 'keep_unlabeled_users has no effect'

    labels = graph_lib.load_label_pickle(cfg, cfg['split_dir'], 'tr')
    assert len(labels) > 0
    w = graph_lib.parameter_dict_from_vector(cfg, np.ones(graph_lib.num_genes(cfg)))
    rec = graph_lib.RecommendationEngine(graph_lib.build_graph(cfg, stage('b_tr'), w), 0.3)
    books = [x[0] for x in rec.generate_recommendations(labels[0][1], ['b'])]
    assert books and all(b.startswith('b') for b in books)
    assert not set(books) & rec.user_follow_dict[labels[0][1]], 'already-saved book recommended'
    print(cfg_name, 'ok | val labels', len(labels), '| recommended', len(books))

# sequential validation: A->B, AB->C, ABC->D are val folds, E stays the test label
seq = os.path.join(tmp, 'seq')
os.makedirs(seq)
pd.DataFrame([(f'b{i}', 'u1', T(i)) for i in range(1, 6)], columns=['book', 'user', 'at']).to_csv(os.path.join(seq, 'saves.csv'), index=False)
cfg = {'dataset_dir': seq, 'split_dir': seq, 'id_prefixes': {}, 'excluded_users': [], 'strict_time_split': True, 'label_relation': 'saves',
       'relations': [{'name': 'saves', 'file': 'saves.csv', 'source_col': 'book', 'source_type': 'book', 'target_col': 'user',
                      'target_type': 'user', 'time_col': 'at', 'weight_key': 'W', 'weight_key_back': 'W_BACK'}]}
books_of = lambda arr: [r[0] for r in arr]
graph_lib.prepare_and_split(cfg)
assert len(graph_lib.load_val_folds(cfg, seq)) == 1
cfg['sequential_val'] = True
graph_lib.prepare_and_split(cfg)
got = [(books_of(a['saves']), books_of(l)) for a, l in graph_lib.load_val_folds(cfg, seq)]
assert got == [(['b1', 'b2', 'b3'], ['b4']), (['b1', 'b2'], ['b3']), (['b1'], ['b2'])], got
assert books_of(graph_lib.load_label_pickle(cfg, seq, 't')) == ['b5']
print('sequential val ok')

# gene count: distinct keys per relation pair stay 2 per relation, tied (undirected) configs get 1
for cfg_name, expected in (('our_data_config.json', 28), ('our_data_union_config.json', 28),
                           ('our_data_undirected_config.json', 14), ('our_data_union_undirected_config.json', 14),
                           ('our_data_hybrid_config.json', 19), ('our_data_union_hybrid_config.json', 19)):
    cfg = graph_lib.load_config(cfg_name)
    assert graph_lib.num_genes(cfg) == expected, f'{cfg_name}: wrong gene count'
    d = graph_lib.parameter_dict_from_vector(cfg, list(range(graph_lib.num_genes(cfg))))
    tied = sum(d[r['weight_key']] == d[r['weight_key_back']] for r in cfg['relations'])
    assert tied == {28: 0, 14: 14, 19: 9}[expected], f'{cfg_name}: tie mismatch'
print('all checks passed')
