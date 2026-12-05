"""
Shared, dataset-config-driven replacement for the logic that used to be
copy-pasted (with hardcoded column/weight names) across 1/2/3/4_*.py.

Everything here is generic over `dataset_config.json`'s "relations" list:
adding/removing a relation changes num_genes, the graph structure and the
split pickles automatically - no edits to this file or the pipeline scripts.
"""
import json
import os
import pickle

import networkx as nx
import pandas as pd
from operator import itemgetter


def load_config(path='dataset_config.json'):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def _label_relation(config):
    name = config['label_relation']
    return next(r for r in config['relations'] if r['name'] == name)


def _user_col(rel):
    """Which side of a relation is the 'acting user', if any."""
    if rel['source_type'] == 'user':
        return rel['source_col']
    if rel['target_type'] == 'user':
        return rel['target_col']
    return None


def _content_col(config):
    """The non-user side of the label relation (what gets recommended)."""
    rel = _label_relation(config)
    return rel['source_col'] if rel['target_type'] == 'user' else rel['target_col']


def content_type_prefix(config):
    rel = _label_relation(config)
    content_type = rel['source_type'] if rel['target_type'] == 'user' else rel['target_type']
    return config['id_prefixes'][content_type]


# ---------------------------------------------------------------------------
# 1_data_split.py side: load raw CSVs, prefix ids, exclude users, leave-one-out
# split every relation using the label relation's per-user cutoff time.
# ---------------------------------------------------------------------------

def _relation_groups_by_file(config):
    groups = {}
    for rel in config['relations']:
        groups.setdefault(rel['file'], []).append(rel)
    return groups


def _prefix_columns(df, relations_in_file, id_prefixes):
    df = df.copy()
    done = set()
    for rel in relations_in_file:
        for col_key, type_key in (('source_col', 'source_type'), ('target_col', 'target_type')):
            col, typ = rel[col_key], rel[type_key]
            if col in done or col not in df.columns:
                continue
            prefix = id_prefixes.get(typ)
            if prefix:
                df[col] = df[col].map(lambda x: prefix + str(x))
            done.add(col)
    return df


def _exclude_users(df, relations_in_file, excluded_users):
    excluded = set(excluded_users)
    for rel in relations_in_file:
        for col_key, type_key in (('source_col', 'source_type'), ('target_col', 'target_type')):
            col, typ = rel[col_key], rel[type_key]
            if typ == 'user' and col in df.columns:
                df = df[~df[col].isin(excluded)]
    return df


def _load_and_prepare_file(dataset_dir, filename, relations_in_file, config):
    df = pd.read_csv(os.path.join(dataset_dir, filename))
    df = _prefix_columns(df, relations_in_file, config['id_prefixes'])
    df = _exclude_users(df, relations_in_file, config['excluded_users'])
    return df


def _group_time_and_user_col(relations_in_file):
    """The column pair that drives this file's leave-one-out split, taken
    from whichever relation in the group declares a time_col + user side."""
    for rel in relations_in_file:
        if rel.get('time_col'):
            uc = _user_col(rel)
            if uc:
                return rel['time_col'], uc
    return None, None


def _compute_cutoffs(label_df, user_col, time_col):
    return [(user_id, group[time_col].max()) for user_id, group in label_df.groupby(user_col)]


def _split_by_cutoffs(df, user_col, time_col, cutoffs, keep_unlabeled=False, keep_future=True):
    # keep_future=False: a user with nothing before the cutoff gets no rows here, instead of their
    # post-cutoff rows leaking into train (only the label file needs the fallback: one-label users stay in train)
    train_parts, test_parts = [], []
    if keep_unlabeled:
        # users without a label row have no cutoff; keep their history instead of dropping it
        train_parts.append(df[~df[user_col].isin({u for u, _ in cutoffs})])
    for user_id, cutoff_time in cutoffs:
        rows = df[df[user_col] == user_id]
        before = rows[rows[time_col] < cutoff_time]
        after = rows[rows[time_col] >= cutoff_time]
        if len(before) > 0 or not keep_future:
            train_parts.append(before)
            test_parts.append(after)
        else:
            train_parts.append(after)
    train = pd.concat(train_parts, ignore_index=True) if train_parts else df.iloc[0:0].copy()
    test = pd.concat(test_parts, ignore_index=True) if test_parts else df.iloc[0:0].copy()
    return train, test


def _extract_relation_df(file_df, rel):
    cols = [rel['source_col'], rel['target_col']]
    if rel.get('extra_weight_col'):
        cols.append(rel['extra_weight_col'])
    return file_df[cols]


def prepare_and_split(config, dataset_dir=None, split_dir=None):
    """Equivalent of the old 1_data_split.py, generalized over config['relations'].
    Writes {relation}_b_tr.pickle / {relation}_b_t.pickle for every relation,
    plus {label_relation}_tr.pickle / {label_relation}_t.pickle for the one
    relation named in config['label_relation'].
    """
    dataset_dir = dataset_dir or config.get('dataset_dir', 'dataset')
    split_dir = split_dir or config.get('split_dir', 'dataset_split')
    os.makedirs(split_dir, exist_ok=True)

    groups = _relation_groups_by_file(config)
    label_rel = _label_relation(config)
    label_file = label_rel['file']
    label_time_col, label_user_col = label_rel['time_col'], _user_col(label_rel)

    prepared = {fname: _load_and_prepare_file(dataset_dir, fname, rels, config) for fname, rels in groups.items()}

    def split_round(round_input):
        cutoffs = _compute_cutoffs(round_input[label_file], label_user_col, label_time_col)
        train_out, label_test_out = {}, None
        for fname, rels in groups.items():
            df = round_input[fname]
            t_col, u_col = _group_time_and_user_col(rels)
            if t_col is None:
                train_out[fname] = df  # no time dimension: same content both stages
                continue
            keep_future = fname == label_file or not config.get('strict_time_split', False)
            before, after = _split_by_cutoffs(df, u_col, t_col, cutoffs, config.get('keep_unlabeled_users', False), keep_future)
            train_out[fname] = before
            if fname == label_file:
                label_test_out = after
        return train_out, label_test_out

    # Round 1: full data -> b_t (train+validation) / t (held-out test labels)
    round1_train, test_labels_df = split_round(prepared)
    # Round 2: b_t -> b_tr (pure training) / tr (held-out validation labels)
    round2_train, val_labels_df = split_round(round1_train)

    def save(stem, df, rel):
        with open(os.path.join(split_dir, f'{stem}.pickle'), 'wb') as f:
            pickle.dump(_extract_relation_df(df, rel), f, protocol=pickle.HIGHEST_PROTOCOL)

    label_name = label_rel['name']
    for rel in config['relations']:
        save(f"{rel['name']}_b_t", round1_train[rel['file']], rel)
        save(f"{rel['name']}_b_tr", round2_train[rel['file']], rel)
    save(f'{label_name}_t', test_labels_df, label_rel)
    save(f'{label_name}_tr', val_labels_df, label_rel)

    if config.get('sequential_val'):
        # keep peeling one label per user off the training data: fold n = {..}_b_tr{n} graph + {..}_tr{n} labels
        train, n_folds = round2_train, 1
        while True:
            train, labels = split_round(train)
            if labels.empty:
                break
            n_folds += 1
            for rel in config['relations']:
                save(f"{rel['name']}_b_tr{n_folds}", train[rel['file']], rel)
            save(f'{label_name}_tr{n_folds}', labels, label_rel)
        with open(os.path.join(split_dir, 'val_folds.txt'), 'w') as f:
            f.write(str(n_folds))


# ---------------------------------------------------------------------------
# 2/3/4_*.py side: load split pickles, build the weighted graph, run PPR.
# ---------------------------------------------------------------------------

def load_relation_arrays(config, split_dir, stage):
    """stage: 'b_tr' (training graph) or 'b_t' (train+validation graph)."""
    arrays = {}
    for rel in config['relations']:
        path = os.path.join(split_dir, f"{rel['name']}_{stage}.pickle")
        with open(path, 'rb') as f:
            df = pickle.load(f)
        cols = [rel['source_col'], rel['target_col']]
        if rel.get('extra_weight_col'):
            cols.append(rel['extra_weight_col'])
        arrays[rel['name']] = df[cols].to_numpy()
    return arrays


def load_label_pickle(config, split_dir, stage):
    """stage: 'tr' (validation labels) or 't' (test labels)."""
    label_rel = _label_relation(config)
    path = os.path.join(split_dir, f"{label_rel['name']}_{stage}.pickle")
    with open(path, 'rb') as f:
        df = pickle.load(f)
    user_col = _user_col(label_rel)
    content_col = _content_col(config)
    return df[[content_col, user_col]].to_numpy()


def load_val_folds(config, split_dir):
    """[(graph arrays, labels)] for validation: one fold, or every fold if config['sequential_val']."""
    n_folds = 1
    if config.get('sequential_val'):
        with open(os.path.join(split_dir, 'val_folds.txt')) as f:
            n_folds = int(f.read())
    return [(load_relation_arrays(config, split_dir, f'b_tr{i}'), load_label_pickle(config, split_dir, f'tr{i}'))
            for i in ['', *range(2, n_folds + 1)]]


def validation_mrr(config, folds, parameter_dict, damping_factor):
    """MRR@10 pooled over every validation label of every fold (each label counts once)."""
    content_type = content_type_prefix(config)
    scores = []
    for relation_arrays, labels in folds:
        engine = RecommendationEngine(build_graph(config, relation_arrays, parameter_dict), damping_factor)
        for content, user in labels:
            if user not in engine.user_follow_dict:
                continue
            top = [x[0] for x in engine.generate_recommendations(user, [content_type])][:10]
            scores.append(1.0 / (1 + top.index(content)) if content in top else 0)
    return sum(scores) / len(scores) if scores else 0


def _gene_keys(config):
    # one gene per distinct weight key (first-appearance order): relations sharing a key share a gene,
    # so weight_key_back == weight_key ties both directions (undirected) and distinct keys stay 2 per relation
    # config['fixed_weights'] ({weight_key: value}) takes a key out of the search: not a gene, always that value
    fixed = config.get('fixed_weights', {})
    keys = []
    for rel in config['relations']:
        for k in (rel['weight_key'], rel['weight_key_back']):
            if k not in keys and k not in fixed:
                keys.append(k)
    return keys


def num_genes(config):
    return len(_gene_keys(config))


def vector_from_parameter_dict(config, parameter_dict):
    return [parameter_dict[k] for k in _gene_keys(config)]


def parameter_dict_from_vector(config, vector):
    return {**config.get('fixed_weights', {}), **dict(zip(_gene_keys(config), vector))}


class InteractionGraph:
    def __init__(self):
        self.graph = nx.MultiDiGraph()

    def add_nodes_from_edge_array(self, edge_array, type_1, type_2):
        nodes = [(x[0], {'type': type_1}) for x in edge_array] + [(x[1], {'type': type_2}) for x in edge_array]
        self.graph.add_nodes_from(nodes)

    def add_edges_from_array(self, array, weight_front, weight_back, has_extra=False):
        if has_extra:
            forward = [(x[0], x[1], weight_front * x[2]) for x in array]
            back = [(x[1], x[0], weight_back * x[2]) for x in array]
        else:
            forward = [(x[0], x[1], weight_front) for x in array]
            back = [(x[1], x[0], weight_back) for x in array]
        self.graph.add_weighted_edges_from(forward)
        self.graph.add_weighted_edges_from(back)


def build_graph(config, relation_arrays, parameter_dict):
    mg = InteractionGraph()
    for rel in config['relations']:
        arr = relation_arrays[rel['name']]
        mg.add_nodes_from_edge_array(arr, rel['source_type'], rel['target_type'])
        mg.add_edges_from_array(
            arr,
            parameter_dict[rel['weight_key']],
            parameter_dict[rel['weight_key_back']],
            has_extra=bool(rel.get('extra_weight_col')),
        )
    return mg


class RecommendationEngine:
    def __init__(self, multigraph, damping_factor=0.3):
        self.graph = nx.DiGraph()
        for u, v, d in multigraph.graph.edges(data=True):
            w = d['weight']
            if self.graph.has_edge(u, v):
                self.graph[u][v]['weight'] += w
            else:
                self.graph.add_edge(u, v, weight=w)
        self.nodes = list(self.graph.nodes)
        self.damping_factor = damping_factor
        self.user_follow_dict = {}
        for n in multigraph.graph.nodes.data():
            if n[1]['type'] == 'user':
                self.user_follow_dict[n[0]] = set([n[0]])
        for e in multigraph.graph.edges:
            if e[0] in self.user_follow_dict:
                self.user_follow_dict[e[0]].add(e[1])

    def generate_ppr(self, user, damping_factor):
        pers = [1 if n == user else 0 for n in self.nodes]
        pers_dict = dict(zip(self.nodes, pers))
        ppr = nx.pagerank(self.graph, alpha=damping_factor, personalization=pers_dict)
        ppr_sorted = dict(sorted(ppr.items(), key=itemgetter(1), reverse=True))
        return [(k, v) for k, v in ppr_sorted.items()]

    def generate_recommendations(self, user, desired_types=None):
        desired_types = desired_types or []
        ppr = self.generate_ppr(user, self.damping_factor)
        return list(filter(
            lambda x: x[0] not in self.user_follow_dict[user] and (len(desired_types) == 0 or x[0][0] in desired_types),
            ppr,
        ))
