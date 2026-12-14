"""Content-only cosine ranking; MRR/HR@3,5,10 with per-label and per-book output."""
import argparse
import csv
import hashlib
from pathlib import Path
import pickle

import numpy as np

import graph_lib
import contents_lib as cl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", nargs="?", default="contents_config.json")
    ap.add_argument("--stage", choices=["test", "val", "all"], default="test")
    ap.add_argument("--cohort", choices=["ppr", "all"], default="ppr",
                    help="ppr matches existing evaluator's eligible-user denominator")
    args = ap.parse_args()
    config = graph_lib.load_config(args.config)
    settings = config["contents"]
    out = Path(settings["output_dir"])
    manifest = cl.read_json(out / "manifest.json")
    if manifest["config"] != config:
        raise ValueError("Config changed since preparation; rerun stages 6-8")
    requests = cl.load_requests(config)
    embeddings = np.load(out / "user_profiles.npz", allow_pickle=False)
    users = dict(zip(embeddings["profile_key"].tolist(), embeddings["embedding"]))
    books = np.load(settings["book_embeddings"], allow_pickle=False)
    ids = [config["id_prefixes"]["book"] + str(x) for x in books["book_id"]]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate book embeddings")
    book_vectors = cl.normalized(books["embedding"])
    meta = cl.read_json(out / "embedding_manifest.json")
    if meta["embedding_model"] != settings["embedding_model"]:
        raise ValueError("Embedding model changed; rerun stage 8")
    if meta["book_embeddings_sha256"] != hashlib.sha256(Path(settings["book_embeddings"]).read_bytes()).hexdigest():
        raise ValueError("Book embeddings changed; rerun stage 8")
    catalog = set(manifest["catalog"])
    if not catalog.issubset(ids):
        raise ValueError("Some catalog books lack embeddings")
    metrics, ranks = [], []
    excluded = 0
    tag = f"{args.stage}_{args.cohort}"
    with (out / f"scores_{tag}.csv").open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["stage", "user_id", "book_id", "content_score", "rank"])
        for request in requests:
            is_val = request["stage"].startswith("val")
            if args.stage != "all" and ((args.stage == "val") != is_val):
                continue
            if args.cohort == "ppr" and not request["ppr_eligible"]:
                excluded += len(request["targets"])
                continue
            key = request["profile_key"]
            saved = cl.read_json(out / "profiles" / f"{key}.json")
            text = cl.profile_text(saved["profile"], request["evidence"])
            if text and meta["profile_text_hashes"].get(key) != cl.digest(text):
                raise ValueError("Profile changed; rerun stage 8")
            no_profile = not text
            ordered = []
            if not no_profile:
                if key not in users:
                    raise ValueError(f"Missing vector: {key}")
                scores = book_vectors @ cl.normalized(np.asarray([users[key]]))[0]
                seen = set(request["seen"])
                ordered = sorted(((book, float(score)) for book, score in zip(ids, scores)
                                  if book in catalog and book not in seen), key=lambda pair: (-pair[1], pair[0]))
                for rank, (book, score) in enumerate(ordered, 1):
                    writer.writerow([request["stage"], request["user_id"], book, score, rank])
            positions = {book: rank for rank, (book, _) in enumerate(ordered, 1)}
            for target in request["targets"]:
                rank = positions.get(target)
                row = {"stage": request["stage"], "user_id": request["user_id"], "target": target,
                       "rank": rank, "no_profile": no_profile,
                       "target_missing": target not in catalog, "target_excluded": target in request["seen"]}
                for k in (3, 5, 10):
                    hit = rank is not None and rank <= k
                    row[f"MRR@{k}"] = 1 / rank if hit else 0.0
                    row[f"HR@{k}"] = int(hit)
                ranks.append(row)
    for scope in (["val", "test"] if args.stage == "all" else [args.stage]):
        rows = [r for r in ranks if (r["stage"].startswith("val") if scope == "val" else r["stage"] == "test")]
        summary = {"stage": scope, "n": len(rows),
                   "users": len({r["user_id"] for r in rows}),
                   "no_profile": sum(r["no_profile"] for r in rows),
                   "target_missing": sum(r["target_missing"] for r in rows),
                   "target_excluded": sum(r["target_excluded"] for r in rows)}
        for k in (3, 5, 10):
            for metric in ("MRR", "HR"):
                name = f"{metric}@{k}"
                summary[name] = float(np.mean([r[name] for r in rows])) if rows else None
        metrics.append(summary)
        # Same tuple ordering as existing PPR evaluation pickles.
        values = tuple([r[name] for r in rows] for name in ("MRR@5", "MRR@10", "HR@5", "HR@10"))
        with (out / f"statistical_significans_contents_{scope}_{args.cohort}.pickle").open("wb") as f:
            pickle.dump((*values, [r["user_id"] for r in rows]), f)
    cl.write_json(out / f"evaluation_{tag}.json", {"summary": metrics, "excluded_labels": excluded, "per_label": ranks})
    for summary in metrics:
        print(summary)


if __name__ == "__main__":
    main()
