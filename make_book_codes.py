"""
Turn book embeddings (embed_books.py) into per-level codes.

  python make_book_codes.py --method kmeans                 # residual K-means
  python make_book_codes.py --method rqvae                  # AutoGraph's DNN + residual quantization
  python make_book_codes.py --method kmeans --k 8 --levels 1

Output: data/ours/processed/book_code_<embedding>_<method>_k<K>_l<levels>.csv
        book_id, code_l1[, code_l2 ...]   (values "<level>_<code>", so levels never share a node)

rqvae uses the model class from third_party/autograph/quantization.py (AutoGraph, copied unchanged); only data loading,
the encoder input size and the codebook size differ from that script.
"""
import argparse
import os
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd

AUTOGRAPH_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'third_party', 'autograph')


def residual_kmeans(x, k, levels, seed):
    from sklearn.cluster import KMeans
    residual, codes = x.astype(np.float64), []
    for _ in range(levels):
        km = KMeans(n_clusters=k, n_init=10, random_state=seed).fit(residual)
        codes.append(km.labels_)
        residual = residual - km.cluster_centers_[km.labels_]
    return np.stack(codes, axis=1)


def rqvae(x, k, levels, seed, epochs):
    sys.path.insert(0, AUTOGRAPH_DIR)
    import torch
    from quantization import RQAutoEncoder  # AutoGraph

    torch.manual_seed(seed)
    np.random.seed(seed)
    # encoder widths from the paper's appendix ({512, 256} -> 32); the script's default (256, 128) does not fit
    config = SimpleNamespace(dim=32, num_quantizers=levels, codebook_size=k, kmeans_init=True,
                             kmeans_iters=500, sample_codes=False, dim_dnn=(x.shape[1], 512, 256, 32))
    model = RQAutoEncoder(config)
    data = torch.tensor(x, dtype=torch.float32)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)

    # loss and hyperparameters as in quantization.py
    model.train()
    for epoch in range(epochs):
        for idx in torch.randperm(len(data)).split(512):
            batch = data[idx]
            rec, _, commit = model(batch)
            rec_loss, commit_loss = (rec - batch).abs().mean(), commit.sum()
            loss = rec_loss + 0.25 * commit_loss
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        if (epoch + 1) % 100 == 0:
            print(f'epoch {epoch + 1}: rec {rec_loss.item():.4f} commit {commit_loss.item():.4f}')

    model.eval()
    with torch.no_grad():
        _, indices, _ = model(data)
    return indices.reshape(len(data), levels).numpy()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--method', required=True, choices=['kmeans', 'rqvae'])
    ap.add_argument('--k', type=int, default=16, help='codes per level')
    ap.add_argument('--levels', type=int, default=2)
    ap.add_argument('--seed', type=int, default=42)
    ap.add_argument('--epochs', type=int, default=1000, help='rqvae only')
    ap.add_argument('--embeddings', default='data/ours/embeddings/books_bge-m3.npz')
    ap.add_argument('--out-dir', default='data/ours/processed')
    args = ap.parse_args()

    saved = np.load(args.embeddings)
    book_id, x = saved['book_id'], saved['embedding']
    assert 1 < args.k < len(book_id), 'k must be below the number of books, otherwise no two books share a code'

    if args.method == 'kmeans':
        codes = residual_kmeans(x, args.k, args.levels, args.seed)
    else:
        codes = rqvae(x, args.k, args.levels, args.seed, args.epochs)
    assert codes.shape == (len(book_id), args.levels) and codes.min() >= 0 and codes.max() < args.k

    out = pd.DataFrame({'book_id': book_id})
    for level in range(args.levels):
        out[f'code_l{level + 1}'] = [f'{level + 1}_{c}' for c in codes[:, level]]
        counts = np.bincount(codes[:, level], minlength=args.k)
        used = counts[counts > 0]
        print(f'level {level + 1}: {len(used)}/{args.k} codes used, books per code min {used.min()} '
              f'median {int(np.median(used))} max {used.max()}, alone in a code {int((used == 1).sum())}')

    tag = os.path.splitext(os.path.basename(args.embeddings))[0].replace('books_', '')
    os.makedirs(args.out_dir, exist_ok=True)
    path = os.path.join(args.out_dir, f'book_code_{tag}_{args.method}_k{args.k}_l{args.levels}.csv')
    out.to_csv(path, index=False)
    print(f'{len(out)} books -> {path}')


if __name__ == '__main__':
    main()
