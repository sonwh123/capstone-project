"""
GA optimization of per-relation edge weights, generalized over
dataset_config.json. num_genes = number of distinct weight keys (2 * len(config['relations']),
or len(...) when weight_key_back == weight_key) - add/remove a relation in the config
and this script adapts automatically.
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
import pygad

import sys
import graph_lib

config_path = sys.argv[1] if len(sys.argv) > 1 else 'dataset_config.json'
config = graph_lib.load_config(config_path)
split_dir = config['split_dir']
result_dir = config.get('result_dir', 'dataset_result')
os.makedirs(result_dir, exist_ok=True)

DAMPING_FACTOR = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3  # pick from 2_graph_based_model_tune.py's output

folds = graph_lib.load_val_folds(config, split_dir)


def gen_build_and_evaluate_graph(parameter_vector):
    weights = graph_lib.parameter_dict_from_vector(config, parameter_vector)
    return graph_lib.validation_mrr(config, folds, weights, DAMPING_FACTOR)


def gen_build_and_evaluate_graph_idx(ga_instance, solution, solution_idx):
    return gen_build_and_evaluate_graph(solution)


''' Genetic algorithm hyperparameter optimization '''
num_generations = 30
num_parents_mating = 4

sol_per_pop = 10
num_genes = graph_lib.num_genes(config)

init_range_low = 0.01
init_range_high = 2

parent_selection_type = "sss"
keep_parents = 1

crossover_type = "uniform"

mutation_type = "random"
mutation_percent_genes = 10
random_mutation_min_val = -0.3
random_mutation_max_val = 0.3

gene_space = {'low': 0.01, 'high': 2}


best_solutions_fitness = []

stop_fitness_value = 0.0
stop_fitness_iterations = 3


def func_generation(ga_instance):
    best_solutions_fitness.append(ga_instance.best_solutions_fitness[-1])
    print(best_solutions_fitness)

    should_stop = False
    if len(best_solutions_fitness) > stop_fitness_iterations:
        should_stop = True
        for i in range(1, stop_fitness_iterations):
            if abs(best_solutions_fitness[-i] - best_solutions_fitness[-(i + 1)]) > stop_fitness_value:
                should_stop = False
    if should_stop:
        return "stop"


ga_instance = pygad.GA(num_generations=num_generations,
                       num_parents_mating=num_parents_mating,
                       fitness_func=gen_build_and_evaluate_graph_idx,
                       sol_per_pop=sol_per_pop,
                       num_genes=num_genes,
                       init_range_low=init_range_low,
                       init_range_high=init_range_high,
                       parent_selection_type=parent_selection_type,
                       keep_parents=keep_parents,
                       crossover_type=crossover_type,
                       mutation_type=mutation_type,
                       mutation_percent_genes=mutation_percent_genes,
                       gene_space=gene_space,
                       random_mutation_min_val=random_mutation_min_val,
                       random_mutation_max_val=random_mutation_max_val,
                       save_best_solutions=True,
                       on_generation=func_generation)

ga_instance.run()

with open(os.path.join(result_dir, 'ga_instance_directed.pickle'), 'wb') as handle:
    pickle.dump(ga_instance, handle, protocol=pickle.HIGHEST_PROTOCOL)

best_solution = ga_instance.best_solutions
best_solution = np.stack(best_solution, axis=0)
best_solution_vector = best_solution[-1]

with open(os.path.join(result_dir, 'genetic_directed.json'), 'w') as outfile:
    json.dump(graph_lib.parameter_dict_from_vector(config, best_solution_vector), outfile)
