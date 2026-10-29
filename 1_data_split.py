"""
Leave-one-out train/validation/test split, generalized over dataset_config.json.
Reads config['dataset_dir'] (raw CSVs), writes config['split_dir'] (pickles).
Add/remove a relation in dataset_config.json - this script needs no edits.
"""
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
graph_lib.prepare_and_split(config)
print(f"Split {len(config['relations'])} relations from '{config['dataset_dir']}' into '{config['split_dir']}'")
