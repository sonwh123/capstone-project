"""Candidate union and calibrated score fusion, independent of graph execution."""
import math


def rrf_score_100(score, rrf_c=60):
    """Use the theoretical RRF maximum (normalized fusion weights sum to one)."""
    if not math.isfinite(rrf_c) or rrf_c<=0 or not math.isfinite(score):
        raise ValueError('Finite scores and a positive RRF constant are required')
    upper=1/(rrf_c+1)
    if score<0 or score>upper+1e-12:
        raise ValueError('Score is outside the normalized-weight RRF range')
    return min(100.0,100.0*score/upper)


def normalize(scores, catalog, method="minmax"):
    if method not in ("minmax", "percentile"):
        raise ValueError(f"Unknown normalization: {method}")
    values = [scores.get(book, 0.0) for book in catalog]
    if not values:
        return {}
    if method == "percentile":
        # Average ranks preserve ties; rescale endpoints to [0,1].
        ordered = sorted(values)
        ranks = {}
        i = 0
        while i < len(ordered):
            j = i + 1
            while j < len(ordered) and ordered[j] == ordered[i]:
                j += 1
            ranks[ordered[i]] = (i + j - 1) / 2
            i = j
        low, high = min(ranks.values()), max(ranks.values())
        return {book: (ranks[scores.get(book, 0.0)] - low) / (high - low)
                if high > low else 0.0 for book in catalog}
    low, high = min(values), max(values)
    return {book: (scores.get(book, 0.0) - low) / (high - low) if high > low else 0.0
            for book in catalog}


def combine(ppr, content, catalog, ppr_n=30, content_n=10, weight=0.8, normalization="minmax", mode="union", rrf_c=60, return_all=False):
    """Normalize over all eligible books; score both signals on every union member."""
    if not 0 <= weight <= 1 or ppr_n <= 0 or content_n <= 0:
        raise ValueError('Invalid fusion settings')
    if mode not in ('union', 'ppr_rerank', 'full', 'rrf') or rrf_c <= 0:
        raise ValueError('Invalid fusion mode or RRF constant')
    catalog = set(catalog)
    def top(scores, n):
        return sorted(catalog.intersection(scores), key=lambda b: (-scores[b], b))[:n]
    ptop, ctop = set(top(ppr, ppr_n)), set(top(content, content_n))
    pn, cn = normalize(ppr, catalog, normalization), normalize(content, catalog, normalization)
    effective = weight if ppr and content else (1.0 if ppr else 0.0)
    candidates = catalog if mode == 'full' else (ptop if mode == 'ppr_rerank' else ptop | ctop)
    # Full-list ranks; absent graph books receive no PPR reciprocal-rank contribution.
    def ranks(scores):
        ordered = sorted(catalog.intersection(scores), key=lambda b: (-scores[b], b))
        result, previous, rank = {}, None, 0
        for index, book in enumerate(ordered, 1):
            if previous is None or scores[book] != previous:
                rank = index
            result[book] = rank
            previous = scores[book]
        return result
    pr, cr = ranks(ppr), ranks(content)
    def fused_score(book):
        score = effective * pn[book] + (1-effective) * cn[book]
        if mode == 'rrf':
            score = (effective / (rrf_c + pr[book]) if book in pr else 0.0) + ((1-effective) / (rrf_c + cr[book]) if book in cr else 0.0)
        return score
    full_scores={book:fused_score(book) for book in catalog}
    low=min(full_scores.values()) if full_scores else 0.0
    high=max(full_scores.values()) if full_scores else 0.0
    rows = []
    for book in (catalog if return_all else candidates):
        score=full_scores[book]
        rows.append(dict(book_id=book, ppr_score=ppr.get(book, 0.0),
                         content_score=content.get(book), ppr_normalized=pn[book],
                         content_normalized=cn[book], effective_ppr_weight=effective,
                         in_ppr_candidates=book in ptop, in_content_candidates=book in ctop,
                         hybrid_score=score,score_100=rrf_score_100(score,rrf_c) if mode=='rrf' else (100*(score-low)/(high-low) if high>low else 0.0),
                         score_scale_min=0.0 if mode=='rrf' else low,score_scale_max=1/(rrf_c+1) if mode=='rrf' else high,score_scale_count=len(catalog),
                         score_scale_method='rrf_theoretical_max' if mode=='rrf' else 'user_eligible_catalog_minmax'))
    return sorted(rows, key=lambda row: (-row['hybrid_score'], row['book_id']))
