"""The statistics behind the scorecard: how sure a mean or a change is, given few songs.

A song is the unit: beats inside a song are far from independent (a loop repeats the same chords, one
wrong chord costs it every time), so counting beats would claim a precision we don't have. Every
interval and test here resamples songs.

  mean_ci        95% bootstrap interval of a mean over songs
  ratio_ci       95% bootstrap interval of a pooled share (sum of hits / sum of counts, e.g. beats right / beats
                 labelled), songs resampled with their counts
  paired         a change on the same songs: mean difference, its 95% bootstrap interval, and an exact
                 two-sided sign-flip test (no assumption on the shape of the differences; exact up to
                 16 songs, 100 000 random flips beyond). With n songs the smallest possible p is
                 2 / 2^n: under 6 songs nothing can reach 5%
  holm           corrects a family of p values: a comparison looks at dozens of scores at once, and
                 one in twenty would pass 5% by chance alone
  detectable     the smallest true change that n songs would catch 80% of the time, from the spread
                 of the differences: a change smaller than this reads "no evidence" even if it is real

Nothing here says a change is good for the music: only that it isn't noise.
"""

from collections.abc import Iterable, Sequence

import numpy as np
import numpy.typing as npt

SEED = 20261030
Z_POWER = 2.8   # 1.96 (5% two-sided) + 0.84 (80% power)
MIN_SONGS = 6


def mean_ci(values: Iterable[float | None], boots: int = 4000) -> tuple[float, float] | None:
    x = np.asarray([v for v in values if v is not None], float)
    if len(x) < 2:
        return None
    means = x[np.random.default_rng(SEED).integers(0, len(x), (boots, len(x)))].mean(1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def ratio_ci(hits: Sequence[float], counts: Sequence[float], boots: int = 4000) -> tuple[float, float] | None:
    h, c = np.asarray(hits, float), np.asarray(counts, float)
    keep = c > 0
    h, c = h[keep], c[keep]
    if len(c) < 2:
        return None
    idx = np.random.default_rng(SEED).integers(0, len(c), (boots, len(c)))
    shares = h[idx].sum(1) / c[idx].sum(1)
    return float(np.percentile(shares, 2.5)), float(np.percentile(shares, 97.5))


def flip_p(diffs: npt.ArrayLike) -> float:
    d = np.asarray(diffs, float)
    d = d[d != 0]
    n = len(d)
    if n == 0:
        return 1.0
    observed = abs(d.sum())
    if n <= 16:
        signs = ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1) * 2 - 1
    else:
        signs = np.random.default_rng(SEED).choice((-1, 1), (100000, n))
    return float(np.mean(np.abs(signs @ d) >= observed - 1e-12))


def paired(before: Sequence[float], after: Sequence[float], boots: int = 4000) -> dict[str, float]:
    """{"diff", "low", "high", "p", "n", "detectable"} of after - before on the same songs."""
    d = np.asarray(after, float) - np.asarray(before, float)
    n = len(d)
    means = d[np.random.default_rng(SEED).integers(0, n, (boots, n))].mean(1)
    sd = float(d.std(ddof=1)) if n > 1 else 0.0
    return {"diff": float(d.mean()), "low": float(np.percentile(means, 2.5)), "high": float(np.percentile(means, 97.5)),
            "p": flip_p(d), "n": n, "detectable": Z_POWER * sd / np.sqrt(n)}


def holm(ps: Sequence[float]) -> list[float]:
    """Holm-adjusted p values, in the order given."""
    order = np.argsort(ps)
    out, top = [0.0] * len(ps), 0.0
    for rank, idx in enumerate(order):
        i = int(idx)
        top = max(top, min(1.0, (len(ps) - rank) * ps[i]))
        out[i] = top
    return out


def verdict(p_adjusted: float, diff: float, n: int, lower_better: bool = False, noise: float = 0.0) -> str:
    if n < MIN_SONGS:
        return "too few songs"
    if p_adjusted >= 0.05 or abs(diff) <= noise:
        return "no evidence"
    return "better" if (diff < 0) == lower_better else "worse"
