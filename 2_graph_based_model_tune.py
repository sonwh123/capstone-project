"""
PPR damping-factor (alpha) tuning, generalized over dataset_config.json.
Builds the uniform-weight (all genes = 1) training graph, evaluates MRR@10
against the validation labels for each alpha candidate. No file output -
read the printed (alpha, MRR) list and hardcode the best alpha into
3_directed_graph_weight_optimization.py / 4_uniform_and_directed_graph_evaluation.py.
"""
import numpy as np
import warnings
try:
    from pandas.errors import SettingWithCopyWarning
except ImportError:
    SettingWithCopyWarning = Warning
warnings.simplefilter(action="ignore", category=SettingWithCopyWarning)

import sys
import graph_lib

config_path = sys.argv[1] if len(sys.argv) > 1 else 'dataset_config.json'
config = graph_lib.load_config(config_path)
split_dir = config['split_dir']
content_type = graph_lib.content_type_prefix(config)

relation_arrays = graph_lib.load_relation_arrays(config, split_dir, stage='b_tr')
val_labels = graph_lib.load_label_pickle(config, split_dir, stage='tr')


def evaluate_with_set(rec_engine, label_set, content_type):
    mrrs_10 = []
    for content, user in label_set:
        if user not in rec_engine.user_follow_dict:
            continue
        rec_list = list(map(lambda x: x[0], rec_engine.generate_recommendations(user, [content_type])))[:10]
        mrr_10 = 1.0 / (1 + rec_list.index(content)) if content in rec_list else 0
        mrrs_10.append(mrr_10)
    return np.mean(mrrs_10)


uniform_weights = graph_lib.parameter_dict_from_vector(config, np.ones(graph_lib.num_genes(config)))

df_list = np.arange(0.1, 1.0, 0.1)
mrr_list = []
for df in df_list:
    graph = graph_lib.build_graph(config, relation_arrays, uniform_weights)
    recommender = graph_lib.RecommendationEngine(graph, df)
    mrr_list.append(evaluate_with_set(recommender, val_labels, content_type))

print(list(zip(df_list, mrr_list)))
