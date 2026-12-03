"""Time-ordered selection, fold-only preprocessing, and explicit label purging."""
from dataclasses import dataclass
import time
import numpy as np


@dataclass
class Scale:
    median: np.ndarray
    mean: np.ndarray
    std: np.ndarray

    @classmethod
    def fit(cls, X):
        X = np.where(np.isfinite(X), X, np.nan)
        if len(X) == 0 or np.any(np.all(np.isnan(X), axis=0)):
            raise ValueError("Empty training data or entirely missing training feature")
        med = np.nanmedian(X, axis=0)
        Z = np.where(np.isfinite(X), X, med)
        std = Z.std(axis=0)
        return cls(med, Z.mean(axis=0), np.where(std < 1e-12, 1.0, std))

    def transform(self, X):
        return np.clip((np.where(np.isfinite(X), X, self.median) - self.mean) / self.std, -8, 8)

    def json(self):
        return {k: getattr(self, k).tolist() for k in ("median", "mean", "std")}


def purged_fold(decisions, label_ends, start, stop, gap_rows=5):
    decisions = np.asarray(decisions, dtype="datetime64[ns]")
    label_ends = np.asarray(label_ends, dtype="datetime64[ns]")
    if len(decisions) != len(label_ends) or np.any(np.diff(decisions) <= np.timedelta64(0, 'ns')):
        raise ValueError("Dates must be aligned, unique and sorted")
    if np.any(np.isnat(decisions)) or np.any(np.isnat(label_ends)) or np.any(label_ends < decisions):
        raise ValueError("Invalid decision or label interval")
    if gap_rows < 0: raise ValueError("Negative gap")
    val = np.flatnonzero((decisions >= np.datetime64(start)) & (decisions < np.datetime64(stop)))
    if not len(val): raise ValueError("Empty validation window")
    # All training is earlier; an after-test embargo is unnecessary in this design.
    train = np.flatnonzero((decisions < decisions[val[0]]) & (label_ends < decisions[val[0]]))
    if gap_rows: train = train[:-gap_rows]
    if len(train) < 30: raise ValueError("Insufficient training rows")
    return train, val


def calibration(z, y):
    mean = z.mean(axis=0)
    centered = z - mean
    denom = np.sum(centered * centered, axis=0)
    slope = np.divide(np.sum(centered * (y-y.mean())[:, None], axis=0), denom,
                      out=np.zeros_like(denom), where=denom > 1e-12)
    return y.mean() - slope * mean, slope


def search(X, y, expressions, folds, penalty=1e-4, batch_size=64):
    if len(X) != len(y) or not np.all(np.isfinite(y)):
        raise ValueError("Labels must be aligned and finite")
    start = time.perf_counter()
    fold_scores, durations = [], []
    row_evals = 0
    for train, val in folds:
        if len(np.intersect1d(train, val)) or max(train) >= min(val):
            raise ValueError("Training must strictly precede validation")
        scale = Scale.fit(X[train])
        Xt, Xv = scale.transform(X[train]), scale.transform(X[val])
        yt, yv = y[train], y[val]
        baseline = np.mean((yv - yt.mean())**2)
        if baseline < 1e-20: raise ValueError("Degenerate baseline")
        scores = []
        t0 = time.perf_counter()
        for i in range(0, len(expressions), batch_size):
            expr = expressions[i:i+batch_size]
            tc, vc = {}, {}
            Zt = np.column_stack([e.compute(Xt, tc) for e in expr])
            Zv = np.column_stack([e.compute(Xv, vc) for e in expr])
            intercept, slope = calibration(Zt, yt)
            pred = intercept + Zv * slope
            scores.extend((np.mean((yv[:,None] - pred)**2, axis=0) / baseline).tolist())
        fold_scores.append(scores)
        durations.append(time.perf_counter() - t0)
        row_evals += len(expressions) * (len(train) + len(val))
    raw_scores = np.asarray(fold_scores).T
    objective = raw_scores.mean(axis=1) + penalty*np.array([e.size for e in expressions])
    order = np.argsort(objective, kind="stable")
    elapsed = time.perf_counter()-start
    return {"winner": int(order[0]), "order": order, "scores": raw_scores,
            "objective": objective, "seconds": elapsed, "fold_seconds": durations,
            "candidate_count": len(expressions), "candidate_fold_fits": len(expressions)*len(folds),
            "candidates_per_second": len(expressions)/elapsed,
            "candidate_fold_fits_per_second": len(expressions)*len(folds)/elapsed,
            "row_formula_evaluations": row_evals, "row_formula_evaluations_per_second": row_evals/elapsed}


def fit_expression(X, y, expr):
    scale = Scale.fit(X)
    z = expr.compute(scale.transform(X))[:,None]
    intercept, slope = calibration(z, y)
    return scale, float(intercept[0]), float(slope[0])


def predict(X, expr, scale, intercept, slope):
    return intercept + slope*expr.compute(scale.transform(X))


def ridge_predict(Xt, yt, Xv, alpha=1.0):
    s = Scale.fit(Xt)
    A, B = s.transform(Xt), s.transform(Xv)
    mean = A.mean(axis=0)
    A, B = A-mean, B-mean
    # Explicit contractions avoid platform-specific matmul floating-point warnings
    # observed on the benchmark host. Same ridge normal equations.
    gram = np.einsum('ni,nj->ij', A, A, optimize=False)
    rhs = np.einsum('ni,n->i', A, yt-yt.mean(), optimize=False)
    coef = np.linalg.solve(gram + alpha*np.eye(A.shape[1]), rhs)
    return yt.mean()+np.einsum('ni,i->n', B, coef, optimize=False)


def paired_block_ci(y, pred, baseline, block=20, repeats=1000, seed=20261202):
    """Conditional interval for fixed-model MSE improvement, not a search-adjusted p-value."""
    d = (y-baseline)**2 - (y-pred)**2
    rng = np.random.default_rng(seed)
    values = []
    for _ in range(repeats):
        starts = rng.integers(0, len(d), size=(len(d)+block-1)//block)
        idx = ((starts[:,None]+np.arange(block)) % len(d)).ravel()[:len(d)]
        values.append(float(d[idx].mean()))
    return {"mse_improvement": float(d.mean()), "ci95": np.quantile(values,[.025,.975]).tolist(),
            "block_rows":block, "replicates":repeats, "search_adjusted":False}
