"""Prepare time-bounded evidence and inspectable LLM requests using existing splits."""
import argparse
from pathlib import Path

import pandas as pd
import graph_lib
import contents_lib as cl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", nargs="?", default="contents_config.json")
    args = ap.parse_args()
    config = graph_lib.load_config(args.config)
    settings = config["contents"]
    # Dedicated split_dir in this config avoids overwriting existing PPR splits.
    graph_lib.prepare_and_split(config)
    labels_rel = graph_lib._label_relation(config)
    labels_raw = cl.read_csv(Path(config["dataset_dir"]) / labels_rel["file"])
    uc = graph_lib._user_col(labels_rel)
    bc = graph_lib._content_col(config)
    tc = labels_rel["time_col"]
    labels_raw["_user"] = config["id_prefixes"]["user"] + labels_raw[uc]
    labels_raw["_book"] = graph_lib.content_type_prefix(config) + labels_raw[bc]
    labels_raw["_time"] = pd.to_datetime(labels_raw[tc], utc=True, errors="raise")
    book_rows = cl.read_csv(Path(settings["raw_text_dir"]) / "books.csv")
    if not book_rows.book_id.is_unique:
        raise ValueError("Duplicate book IDs")
    catalog = set(config["id_prefixes"]["book"] + book_rows.book_id)
    n = int((Path(config["split_dir"]) / "val_folds.txt").read_text()) if config.get("sequential_val") else 1
    stages = [((f"val{i}" if config.get("sequential_val") else "val"),
               "tr" + (str(i) if i > 1 else ""), "b_tr" + (str(i) if i > 1 else ""))
              for i in range(1, n + 1)]
    stages.append(("test", "t", "b_t"))
    requests = []
    for name, label_stage, graph_stage in stages:
        labels = graph_lib.load_label_pickle(config, config["split_dir"], label_stage)
        arrays = graph_lib.load_relation_arrays(config, config["split_dir"], graph_stage)
        seen = {}
        eligible = set()
        for rel in config["relations"]:
            for row in arrays[rel["name"]]:
                for index, side in ((0, "source"), (1, "target")):
                    if rel[side + "_type"] == "user":
                        user, neighbor = row[index], row[1-index]
                        eligible.add(user)
                        if neighbor.startswith(config["id_prefixes"]["book"]):
                            seen.setdefault(user, set()).add(neighbor)
        for user in sorted({str(row[1]) for row in labels}):
            targets = sorted({str(b) for b, u in labels if u == user})
            matched = labels_raw[(labels_raw._user == user) & labels_raw._book.isin(targets)]
            if matched.empty:
                raise ValueError(f"No timestamp for {name}/{user}")
            cutoff = matched._time.min()
            evidence = cl.collect_evidence(config, user, cutoff)
            payload = {"as_of": cutoff.isoformat(), "evidence": evidence}
            messages = [{"role": "system", "content": cl.profile_prompt(settings)},
                        {"role": "user", "content": __import__("json").dumps(payload, ensure_ascii=False)}]
            key = cl.digest({"messages": messages, "model": settings["llm_model"]})
            requests.append({"stage": name, "user_id": user, "targets": targets,
                             "cutoff": cutoff.isoformat(), "seen": sorted(seen.get(user, set())),
                             "ppr_eligible": user in eligible, "profile_key": key,
                             "messages": messages, "evidence": evidence})
    out = Path(settings["output_dir"])
    cl.write_json(out / "requests.json", requests)
    cl.write_json(out / "manifest.json", {"config": config, "catalog": sorted(catalog),
                  "note": "Text snapshot lacks modification history and catalog creation times.",
                  "stages": {name: {"users": sum(r["stage"] == name for r in requests),
                                    "labels": sum(len(r["targets"]) for r in requests if r["stage"] == name)}
                             for name, _, _ in stages}})
    unique = {r["profile_key"] for r in requests if r["evidence"]}
    print(f"{len(requests)} stage/user requests; {len(unique)} unique nonempty LLM inputs -> {out}")


if __name__ == "__main__":
    main()
