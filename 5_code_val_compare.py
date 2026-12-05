"""
Validation-only comparison of book-code candidates (make_book_codes.py output), uniform weights, no GA, no test.
For every graph variant it prints how many validation answers the user can reach at all and the MRR@10.

  python 5_code_val_compare.py our_data_union_config.json        # single validation split
  python 5_code_val_compare.py our_data_union_seq_config.json    # sequential validation

Variants: no author/publisher, author+publisher, code only, author+publisher+code (code only = no author/publisher).
The base config supplies everything else (label relation, sequential_val, ...). Code relations are added in memory;
their split goes to a separate folder, so the base config's own split and results are not touched.
"""
import csv
import os
import sys
import warnings

import networkx as nx
import numpy as np

import graph_lib

warnings.simplefilter('ignore')

CANDIDATES = {  # name -> (file, levels)
    'kmeans_k8_l1': ('book_code_bge-m3_kmeans_k8_l1.csv', 1),
    'kmeans_k16_l1': ('book_code_bge-m3_kmeans_k16_l1.csv', 1),
    'rqvae_k8_l1': ('book_code_bge-m3_rqvae_k8_l1.csv', 1),
    'rqvae_k16_l1': ('book_code_bge-m3_rqvae_k16_l1.csv', 1),
    'kmeans_k8_l2': ('book_code_bge-m3_kmeans_k8_l2.csv', 2),
    'rqvae_k16_l2': ('book_code_bge-m3_rqvae_k16_l2.csv', 2),
}
ALPHAS = [0.5, 0.8]
AUTHOR_PUBLISHER = {'book_author', 'book_publisher'}


def code_relations(name):
    file, levels = CANDIDATES[name]
    return [{'name': f'code_{name}_{lv}', 'file': file, 'source_col': 'book_id', 'source_type': 'book',
             'target_col': f'code_l{lv}', 'target_type': 'code',
             'weight_key': f'W_CODE_{name}_{lv}'.upper(), 'weight_key_back': f'W_CODE_{name}_{lv}'.upper()}
            for lv in range(1, levels + 1)]


def evaluate(config, folds):
    """[(label count, reachable count, MRR@10)] per alpha, pooled over every label of every fold."""
    prefix = graph_lib.content_type_prefix(config)
    weights = graph_lib.parameter_dict_from_vector(config, np.ones(graph_lib.num_genes(config)))
    n = reach = 0
    rr = {a: [] for a in ALPHAS}
    for arrays, labels in folds:
        engine = graph_lib.RecommendationEngine(graph_lib.build_graph(config, arrays, weights))
        for content, user in labels:
            if user not in engine.user_follow_dict:
                continue
            n += 1
            reach += content in nx.descendants(engine.graph, user)
            for a in ALPHAS:
                engine.damping_factor = a
                top = [x[0] for x in engine.generate_recommendations(user, [prefix])][:10]
                rr[a].append(1.0 / (1 + top.index(content)) if content in top else 0)
    return [(n, reach, float(np.mean(rr[a]))) for a in ALPHAS]


def main():
    base = graph_lib.load_config(sys.argv[1])
    full = dict(base)
    full['id_prefixes'] = {**base['id_prefixes'], 'code': 'k'}  # 'k': must differ from the book prefix, or codes get recommended
    full['relations'] = base['relations'] + [r for name in CANDIDATES for r in code_relations(name)]
    full['split_dir'] = base['split_dir'].replace('_split', '_codecmp_split')
    assert full['split_dir'] != base['split_dir']
    if not os.path.exists(os.path.join(full['split_dir'], 'book_author_b_tr.pickle')):
        graph_lib.prepare_and_split(full)

    def variant(drop_author_publisher, code):
        rels = [r for r in base['relations'] if not (drop_author_publisher and r['name'] in AUTHOR_PUBLISHER)]
        return {**full, 'relations': rels + (code_relations(code) if code else [])}

    variants = [('author/publisher 없음, 코드 없음', variant(True, None)), ('author+publisher', variant(False, None))]
    for name in CANDIDATES:
        variants += [(f'코드만 {name}', variant(True, name)), (f'author+publisher+코드 {name}', variant(False, name))]

    out_dir = 'outputs/our_code_compare'
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, os.path.basename(sys.argv[1]).replace('_config.json', '.csv'))
    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['variant', 'alpha', 'labels', 'reachable', 'mrr10'])
        for label, config in variants:
            folds = graph_lib.load_val_folds(config, full['split_dir'])
            for a, (n, reach, mrr) in zip(ALPHAS, evaluate(config, folds)):
                print(f'{label:45s} alpha {a}: reachable {reach}/{n}  MRR@10 {mrr:.4f}', flush=True)
                w.writerow([label, a, n, reach, f'{mrr:.4f}'])
                f.flush()
    print('->', out_path)


if __name__ == '__main__':
    main()
