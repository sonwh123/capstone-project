"""GA 결과(dataset_result/) + 학습 그래프 -> 인터랙티브 HTML 하나.

사용: cd ga_ppr_pipeline && python viz/build_viz.py [--max-users 60] [--out viz/ppr_viewer.html]
 - 탭1 사용자 추천 경로: 사용자별 PPR Top-K 추천과 시작 user -> 추천 course 경로 (uniform / GA 전환)
 - 탭2 GA 가중치 변화: ga_instance_directed.pickle 의 best_solutions(세대별 최고 해)를 스키마 그래프로
세대 수는 pickle에서 읽으므로 GA가 몇 세대에서 끝나도 그대로 동작한다.
"""
import argparse, json, os, pickle, random, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
os.chdir(ROOT)
sys.path.insert(0, ROOT)
import graph_lib  # noqa: E402

DAMPING = 0.3  # 4_uniform_and_directed_graph_evaluation.py 와 동일


class _Stub:
    """pygad / 학습 스크립트의 함수는 없어도 되므로 pickle을 열 때만 쓰는 껍데기."""
    def __init__(self, *a, **k): pass
    def __getattr__(self, n):
        if n.startswith("__"): raise AttributeError(n)
        return lambda *a, **k: None


class _Loader(pickle.Unpickler):
    def find_class(self, mod, name):
        try:
            return super().find_class(mod, name)
        except Exception:
            return _Stub if mod.startswith("pygad") else (lambda *a, **k: None)


def load_ga(result_dir, config):
    o = _Loader(open(os.path.join(result_dir, "ga_instance_directed.pickle"), "rb")).load()
    sols = np.array([list(map(float, s)) for s in o.best_solutions])
    fit = [float(x) for x in o.best_solutions_fitness]
    w = json.load(open(os.path.join(result_dir, "genetic_directed.json")))
    # gene 이름: 최종 json과 마지막 해가 일치하면 json 키 순서(= GA를 돌린 시점의 순서), 아니면 현재 config 순서
    cfg_names = [k for r in config["relations"] for k in (r["weight_key"], r["weight_key_back"])]
    if len(w) == sols.shape[1] and np.allclose(sols[-1], list(w.values())):
        names = list(w)
    elif len(cfg_names) == sols.shape[1]:
        names = cfg_names
        print("경고: genetic_directed.json 과 마지막 세대가 달라 config 순서로 gene 이름을 붙였습니다.")
    else:
        sys.exit(f"gene 수({sols.shape[1]})와 이름을 맞출 수 없습니다.")
    done, total = int(o.generations_completed), int(o.num_generations)
    return names, sols, fit, w, f"{done}/{total} 세대 완료" + (" (조기 종료)" if done < total else "")


def load_split(config):
    arrays = graph_lib.load_relation_arrays(config, config["split_dir"], "b_t")
    labels = graph_lib.load_label_pickle(config, config["split_dir"], "t")
    return arrays, labels


def metrics(result_dir):
    out = {}
    for key, f in (("uniform", "graph-based_uniform"), ("ga", "directed_graph_optimized")):
        o = pickle.load(open(os.path.join(result_dir, f"statistical_significans_{f}.pickle"), "rb"))
        out[key] = {n: round(float(np.mean(v)), 4) for n, v in zip(("MRR5", "MRR10", "HR5", "HR10"), o[:4])}
    return out


def top_paths(g, osum, user, rec, k=3):
    """user -> rec 길이 2~3 경로 중 전이확률 곱이 큰 k개 (PPR이 실제로 흐르는 길의 근사)."""
    p = lambda a, b: g[a][b]["weight"] / osum[a]
    pred = set(g.predecessors(rec))
    res = []
    for a in g.successors(user):
        if a == rec: continue
        pa = p(user, a)
        if a in pred:
            res.append(([a], pa * p(a, rec)))
        for b in g.successors(a):
            if b in pred and b not in (user, a, rec):
                res.append(([a, b], pa * p(a, b) * p(b, rec)))
    res.sort(key=lambda x: -x[1])
    return [{"n": n, "s": s} for n, s in res[:k]]


def recommend(engine, osum, user, truth, ctype, topk):
    ranked = engine.generate_recommendations(user, [ctype])
    ids = [x[0] for x in ranked]
    rank = ids.index(truth) + 1 if truth in ids else None
    pick = ranked[:topk]
    if rank and rank > topk:
        pick = pick + [ranked[rank - 1]]
    recs = [{"id": n, "score": s, "rank": ids.index(n) + 1, "truth": n == truth,
             "paths": top_paths(engine.graph, osum, user, n)} for n, s in pick]
    return rank, recs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="dataset_config.json")
    ap.add_argument("--max-users", type=int, default=60, help="0 = 테스트 사용자 전체 (느림)")
    ap.add_argument("--topk", type=int, default=5)
    ap.add_argument("--out", default=os.path.join(HERE, "ppr_viewer.html"))
    a = ap.parse_args()

    config = graph_lib.load_config(a.config)
    result_dir = config.get("result_dir", "dataset_result")
    ctype = graph_lib.content_type_prefix(config)

    names, sols, fit, w_final, ga_note = load_ga(result_dir, config)
    idx = {n: i for i, n in enumerate(names)}
    rels, skipped = [], []
    for r in config["relations"]:
        f, b = idx.get(r["weight_key"]), idx.get(r["weight_key_back"])
        if f is None or b is None:
            skipped.append(r["name"]); continue
        rels.append({"name": r["name"], "src": r["source_type"], "tgt": r["target_type"],
                     "fwd": sols[:, f].round(4).tolist(), "back": sols[:, b].round(4).tolist()})
    unused = [n for n in names if n not in {k for r in config["relations"] for k in (r["weight_key"], r["weight_key_back"])}]

    arrays, labels = load_split(config)
    weights = {"uniform": graph_lib.parameter_dict_from_vector(config, np.ones(graph_lib.num_genes(config))),
               "ga": w_final}
    engines = {}
    for mode, wd in weights.items():
        g = graph_lib.build_graph(config, arrays, wd)
        e = graph_lib.RecommendationEngine(g, DAMPING)
        engines[mode] = (e, dict(e.graph.out_degree(weight="weight")))

    pairs = [(str(c), str(u)) for c, u in labels if str(u) in engines["ga"][0].user_follow_dict]
    random.Random(0).shuffle(pairs)
    if a.max_users: pairs = pairs[:a.max_users]
    users = []
    for i, (truth, user) in enumerate(pairs, 1):
        item = {"id": user, "truth": truth, "ranks": {}, "modes": {}}
        for mode, (e, osum) in engines.items():
            rank, recs = recommend(e, osum, user, truth, ctype, a.topk)
            item["ranks"][mode], item["modes"][mode] = rank, recs
        users.append(item)
        print(f"\r{i}/{len(pairs)}", end="", flush=True)
    print()

    data = {"prefix": {v: k for k, v in config["id_prefixes"].items()}, "metrics": metrics(result_dir),
            "ga": {"rels": rels, "fitness": fit, "note": ga_note, "skipped": skipped, "unused": unused},
            "users": users, "topk": a.topk}
    html = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    html = html.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    open(a.out, "w", encoding="utf-8").write(html)
    print(f"저장: {a.out}  (GA {len(fit)}개 시점, 사용자 {len(users)}명, config에 없는 gene {unused})")


if __name__ == "__main__":
    main()
