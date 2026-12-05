"""Export natural-language profiles and evaluated Top-3 book titles/descriptions.

Run after stage 9:
    python 10_export_contents_top3.py contents_config.json
    python 10_export_contents_top3.py contents_config.json --stage test
"""
import argparse
import csv
import json
import math
import os
from pathlib import Path


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def read_rows(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def build_rows(config, requests, scores, evaluation):
    settings = config["contents"]
    out = Path(settings["output_dir"])
    book_prefix = config["id_prefixes"]["book"]
    books = {}
    for book in read_rows(Path(settings["raw_text_dir"]) / "books.csv"):
        key = book_prefix + book["book_id"]
        if key in books:
            raise ValueError(f"Duplicate book_id in raw text: {key}")
        books[key] = book
    request_map = {(r["stage"], r["user_id"]): r for r in requests}
    if len(request_map) != len(requests):
        raise ValueError("Duplicate stage/user in requests.json")
    eligible = {(r["stage"], r["user_id"]) for r in evaluation["per_label"]}
    top = {}
    for score in scores:
        key = (score["stage"], score["user_id"])
        if key not in eligible:
            continue
        rank = int(score["rank"])
        if rank < 1:
            raise ValueError(f"Invalid rank for {key}: {rank}")
        if rank > 3:
            continue
        if not math.isfinite(float(score["content_score"])):
            raise ValueError(f"Nonfinite content score for {key}")
        slots = top.setdefault(key, {})
        if rank in slots:
            raise ValueError(f"Duplicate rank {rank} for {key}")
        if score["book_id"] not in books:
            raise ValueError(f"Missing book text: {score['book_id']}")
        slots[rank] = score
    rows = []
    for key in sorted(eligible):
        if key not in request_map:
            raise ValueError(f"Evaluation has an unknown stage/user: {key}")
        request = request_map[key]
        profile_path = out / "profiles" / f"{request['profile_key']}.json"
        profile = read_json(profile_path)["profile"]
        # Same positive profile text used by the embedding stage.
        text = "\n".join(
            item["text"].strip()
            for field in ("interests", "preferences")
            for item in profile[field]
        )
        row = {
            "stage": key[0], "user_id": key[1], "profile_as_of": request["cutoff"],
            "user_profile": text,
            "negative_preferences": "\n".join(item["text"] for item in profile["negative_preferences"]),
            "no_profile": not bool(text),
        }
        slots = top.get(key, {})
        if slots and sorted(slots) != list(range(1, len(slots) + 1)):
            raise ValueError(f"Nonconsecutive Top-3 ranks for {key}")
        if not text and slots:
            raise ValueError(f"Empty profile unexpectedly has recommendations: {key}")
        for rank in (1, 2, 3):
            score = slots.get(rank)
            book = books[score["book_id"]] if score else {}
            row.update({
                f"top{rank}_book_id": score["book_id"] if score else "",
                f"top{rank}_title": book.get("title", ""),
                f"top{rank}_description": book.get("description", ""),
                f"top{rank}_content_score": score["content_score"] if score else "",
            })
        rows.append(row)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("config", nargs="?", default="contents_config.json")
    parser.add_argument("--stage", choices=["all", "val", "test"], default="all")
    parser.add_argument("--cohort", choices=["ppr", "all"], default="ppr")
    parser.add_argument("--output", help="CSV output path")
    args = parser.parse_args()
    config = read_json(args.config)
    out = Path(config["contents"]["output_dir"])
    manifest = read_json(out / "manifest.json")
    if manifest["config"] != config:
        raise ValueError("Config differs from prepared inputs; rerun stages 6-9")
    tag = f"{args.stage}_{args.cohort}"
    scores_path = out / f"scores_{tag}.csv"
    evaluation_path = out / f"evaluation_{tag}.json"
    # Allow stage-specific exports from a previously generated --stage all evaluation.
    if args.stage != "all" and not (scores_path.exists() and evaluation_path.exists()):
        tag = f"all_{args.cohort}"
        scores_path = out / f"scores_{tag}.csv"
        evaluation_path = out / f"evaluation_{tag}.json"
    if not (scores_path.exists() and evaluation_path.exists()):
        raise FileNotFoundError(
            f"Run stage 9 first: python 9_contents_evaluation.py {args.config} "
            f"--stage {args.stage} --cohort {args.cohort}")
    evaluation = read_json(evaluation_path)
    if args.stage != "all":
        evaluation["per_label"] = [
            r for r in evaluation["per_label"]
            if (r["stage"] == "test" if args.stage == "test" else r["stage"].startswith("val"))]
    rows = build_rows(config, read_json(out / "requests.json"), read_rows(scores_path), evaluation)
    destination = Path(args.output) if args.output else out / f"contents_top3_profiles_{args.stage}_{args.cohort}.csv"
    protected = {Path(args.config).resolve(), scores_path.resolve(), evaluation_path.resolve(),
                 (out / "manifest.json").resolve(), (out / "requests.json").resolve(),
                 (Path(config["contents"]["raw_text_dir"]) / "books.csv").resolve()}
    if destination.suffix.lower() != ".csv" or destination.resolve() in protected:
        raise ValueError("Choose a separate .csv output path")
    headers = ["stage", "user_id", "profile_as_of", "user_profile", "negative_preferences", "no_profile"]
    for rank in (1, 2, 3):
        headers.extend(f"top{rank}_{field}" for field in ("book_id", "title", "description", "content_score"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(".csv.tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temporary, destination)
    print(f"Exported {len(rows)} stage/user rows -> {destination}")
    print(f"Empty profiles retained with blank recommendations: {sum(r['no_profile'] for r in rows)}")


if __name__ == "__main__":
    main()
