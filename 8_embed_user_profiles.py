"""Embed generated profiles in the same model space as the book embeddings."""
import argparse
from pathlib import Path

import numpy as np

import graph_lib
import contents_lib as cl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", nargs="?", default="contents_config.json")
    args = ap.parse_args()
    config = graph_lib.load_config(args.config)
    settings = config["contents"]
    out = Path(settings["output_dir"])
    requests = cl.load_requests(config)
    keys, texts = [], []
    for key, request in {r["profile_key"]: r for r in requests}.items():
        path = out / "profiles" / f"{key}.json"
        if not path.exists():
            raise FileNotFoundError(f"Missing profile {key}; finish step 7 first")
        profile = cl.read_json(path)["profile"]
        text = cl.profile_text(profile, request["evidence"])
        if text:
            keys.append(key)
            texts.append(text)
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(settings["embedding_model"])
    books = np.load(settings["book_embeddings"], allow_pickle=False)
    dimension = books["embedding"].shape[1]
    vectors = (model.encode(texts, batch_size=8, normalize_embeddings=True, show_progress_bar=True)
               if texts else np.empty((0, dimension), dtype=np.float32))
    if vectors.shape != (len(keys), dimension):
        raise ValueError("User/book embedding dimensions differ; use the exact same embedding model")
    path = out / "user_profiles.npz"
    temp = out / "user_profiles.tmp.npz"
    np.savez(temp, profile_key=np.asarray(keys, dtype=str), embedding=vectors)
    temp.replace(path)
    cl.write_json(out / "embedding_manifest.json", {
        "embedding_model": settings["embedding_model"],
        "book_embeddings_sha256": __import__("hashlib").sha256(Path(settings["book_embeddings"]).read_bytes()).hexdigest(),
        "profile_text_hashes": {k: cl.digest(t) for k, t in zip(keys, texts)}})
    print(f"{len(keys)} profiles, dimension={dimension} -> {path}")


if __name__ == "__main__":
    main()
