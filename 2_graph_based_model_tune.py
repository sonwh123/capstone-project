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
folds = graph_lib.load_val_folds(config, split_dir)

uniform_weights = graph_lib.parameter_dict_from_vector(config, np.ones(graph_lib.num_genes(config)))

df_list = np.arange(0.1, 1.0, 0.1)
mrr_list = [graph_lib.validation_mrr(config, folds, uniform_weights, df) for df in df_list]

print(list(zip(df_list, mrr_list)))
