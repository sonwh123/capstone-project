"""
Final test-set evaluation (Uniform vs GA-optimized weights), generalized
over dataset_config.json.
"""
import json
import os
import pickle
import warnings
try:
    from pandas.errors import SettingWithCopyWarning
except ImportError:
    SettingWithCopyWarning = Warning
warnings.simplefilter(action="ignore", category=SettingWithCopyWarning)

import numpy as np

import sys
import graph_lib

config_path = sys.argv[1] if len(sys.argv) > 1 else 'dataset_config.json'
config = graph_lib.load_config(config_path)
split_dir = config['split_dir']
result_dir = config.get('result_dir', 'dataset_result')
os.makedirs(result_dir, exist_ok=True)
content_type = graph_lib.content_type_prefix(config)

DAMPING_FACTOR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3  # pick from 2_graph_based_model_tune.py's output

relation_arrays = graph_lib.load_relation_arrays(config, split_dir, stage='b_t')
test_labels = graph_lib.load_label_pickle(config, split_dir, stage='t')


def evaluate_with_set(rec_engine, label_set, content_type):
    mrrs_5, mrrs_10, hrs_5, hrs_10, users = [], [], [], [], []
    for content, user in label_set:
        if user not in rec_engine.user_follow_dict:
            continue
        rec_list = list(map(lambda x: x[0], rec_engine.generate_recommendations(user, [content_type])))
        rec_list_10 = rec_list[:10]
        rec_list_5 = rec_list[:5]

        mrr_5 = mrr_10 = hr_5 = hr_10 = 0
        if content in rec_list_10:
            mrr_10 = 1.0 / (1 + rec_list_10.index(content))
            hr_10 = 1
            if content in rec_list_5:
                mrr_5 = 1.0 / (1 + rec_list_5.index(content))
                hr_5 = 1
        mrrs_5.append(mrr_5)
        mrrs_10.append(mrr_10)
        hrs_5.append(hr_5)
        hrs_10.append(hr_10)
        users.append(user)

    print("MRR5 %f" % np.mean(mrrs_5))
    print("MRR10 %f" % np.mean(mrrs_10))
    print("HR5 %f" % np.mean(hrs_5))
    print("HR10 %f" % np.mean(hrs_10))
    return (mrrs_5, mrrs_10, hrs_5, hrs_10, users)


# Uniform weights.
uniform_weights = graph_lib.parameter_dict_from_vector(config, np.ones(graph_lib.num_genes(config)))
graph = graph_lib.build_graph(config, relation_arrays, uniform_weights)
recommender = graph_lib.RecommendationEngine(graph, DAMPING_FACTOR)
evaluation = evaluate_with_set(recommender, test_labels, content_type)

with open(os.path.join(result_dir, 'statistical_significans_graph-based_uniform.pickle'), 'wb') as handle:
    pickle.dump(evaluation, handle, protocol=pickle.HIGHEST_PROTOCOL)


# Genetically optimised weights.
with open(os.path.join(result_dir, 'genetic_directed.json'), 'r') as json_file:
    ga_weights = json.load(json_file)

graph = graph_lib.build_graph(config, relation_arrays, ga_weights)
recommender = graph_lib.RecommendationEngine(graph, DAMPING_FACTOR)
evaluation = evaluate_with_set(recommender, test_labels, content_type)

with open(os.path.join(result_dir, 'statistical_significans_directed_graph_optimized.pickle'), 'wb') as handle:
    pickle.dump(evaluation, handle, protocol=pickle.HIGHEST_PROTOCOL)
