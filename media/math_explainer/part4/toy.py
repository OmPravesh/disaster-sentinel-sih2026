"""A tiny, clearly-labelled toy dataset and a minimal CART / random forest in numpy, for the Part 4 visuals.

The real flood model (models/flood_model.joblib) uses 6 features and 12,000 training rows; its real numbers are
quoted separately in the scenes. This toy only illustrates *how* splits, trees and forests work, in 2D.
"""
from __future__ import annotations

import numpy as np

CLASSES = ["Safe", "Warning", "Hazardous"]


def toy_data(n=180, seed=3):
    rng = np.random.default_rng(seed)
    lvl = rng.uniform(1.0, 12.0, n)          # water level (m)
    rain = rng.uniform(0.0, 300.0, n)        # rainfall total (mm)
    score = 0.55 * (lvl / 12) + 0.45 * (rain / 300) + rng.normal(0, 0.07, n)
    y = np.where(score > 0.78, 2, np.where(score > 0.5, 1, 0))
    return np.column_stack([lvl, rain]), y


def gini(y):
    if len(y) == 0:
        return 0.0
    p = np.bincount(y, minlength=3) / len(y)
    return float(1 - (p**2).sum())


def split_scan(X, y, f, thresholds):
    out = []
    for t in thresholds:
        L, R = y[X[:, f] <= t], y[X[:, f] > t]
        out.append((len(L) * gini(L) + len(R) * gini(R)) / len(y))
    return np.array(out)


def best_split(X, y, feats):
    best = (None, None, gini(y))
    for f in feats:
        vals = np.unique(X[:, f])
        for t in (vals[:-1] + vals[1:]) / 2:
            g = split_scan(X, y, f, [t])[0]
            if g < best[2] - 1e-12:
                best = (f, t, g)
    return best


def grow(X, y, depth, max_depth, rng=None, max_features=None, box=(1.0, 12.0, 0.0, 300.0)):
    """Returns a list of leaves: (x0, x1, y0, y1, class) and a list of splits for drawing."""
    leaves, splits = [], []

    def rec(idx, d, bx):
        yy = y[idx]
        if d >= max_depth or gini(yy) == 0 or len(idx) < 2:
            leaves.append((*bx, int(np.bincount(yy, minlength=3).argmax()) if len(yy) else 0))
            return
        feats = [0, 1] if max_features is None else list(rng.choice(2, max_features, replace=False))
        f, t, _ = best_split(X[idx], yy, feats)
        if f is None:
            leaves.append((*bx, int(np.bincount(yy, minlength=3).argmax())))
            return
        x0, x1, y0, y1 = bx
        splits.append((f, t, bx, d))
        li, ri = idx[X[idx, f] <= t], idx[X[idx, f] > t]
        rec(li, d + 1, (x0, t, y0, y1) if f == 0 else (x0, x1, y0, t))
        rec(ri, d + 1, (t, x1, y0, y1) if f == 0 else (x0, x1, t, y1))

    rec(np.arange(len(y)), depth, box)
    return leaves, splits


def classify(leaves, p):
    for x0, x1, y0, y1, c in leaves:
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            return c
    return 0


def forest_map(X, y, n_trees=40, grid=(36, 24), seed=1):
    rng = np.random.default_rng(seed)
    trees = []
    for _ in range(n_trees):
        b = rng.integers(0, len(y), len(y))
        leaves, _ = grow(X[b], y[b], 0, 30, rng=rng, max_features=1)
        trees.append(leaves)
    gx, gy = grid
    xs = np.linspace(1.0, 12.0, gx + 1)
    ys = np.linspace(0.0, 300.0, gy + 1)
    cells = []
    for i in range(gx):
        for j in range(gy):
            p = ((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2)
            votes = np.bincount([classify(t, p) for t in trees], minlength=3)
            cells.append((xs[i], xs[i + 1], ys[j], ys[j + 1], int(votes.argmax())))
    return cells
