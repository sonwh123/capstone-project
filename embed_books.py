"""
Embed every book's "title\\ndescription" with a text-embedding model.

  python embed_books.py                              # BAAI/bge-m3
  python embed_books.py --model nlpai-lab/KURE-v1

Output: data/ours/embeddings/books_<model>.npz (book_id, embedding; L2-normalised).
Author/publisher are left out on purpose: they are separate graph relations.
"""
import argparse
import os
import re

import numpy as np
import pandas as pd

# only real HTML tags: Korean descriptions may use <...> around work titles
HTML_TAG = re.compile(r'</?(?:b|i|u|p|br|em|strong)\b[^>]*>', re.IGNORECASE)


def book_text(title, description):
    parts = [str(title).strip()]
    if pd.notna(description):
        parts.append(HTML_TAG.sub('', str(description)).strip())
    return '\n'.join(p for p in parts if p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', default='data/ours/raw_text/books.csv')
    ap.add_argument('--model', default='BAAI/bge-m3')
    ap.add_argument('--out-dir', default='data/ours/embeddings')
    args = ap.parse_args()

    books = pd.read_csv(args.input)
    assert books.book_id.is_unique and books.title.notna().all(), 'book_id must be unique and every book needs a title'
    texts = [book_text(t, d) for t, d in zip(books.title, books.description)]

    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(args.model)
    emb = model.encode(texts, batch_size=8, normalize_embeddings=True, show_progress_bar=True)
    assert emb.shape[0] == len(books) and np.isfinite(emb).all()

    os.makedirs(args.out_dir, exist_ok=True)
    out = os.path.join(args.out_dir, f"books_{args.model.split('/')[-1]}.npz")
    np.savez(out, book_id=books.book_id.to_numpy(), embedding=emb)
    print(f'{len(books)} books ({int(books.description.isna().sum())} title only), dim {emb.shape[1]} -> {out}')


if __name__ == '__main__':
    main()
