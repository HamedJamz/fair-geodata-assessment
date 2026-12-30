"""Sampling uncertainty of the results."""
import numpy as np


def wilson_interval(passed: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95 % Wilson interval of a pass rate, in percent. Also valid for rates near 0 or 100 %.

    The finite size of small repositories is ignored, so the interval is slightly too wide there.
    """
    p = passed / n
    centre = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return 100 * max(centre - half, 0.0), 100 * min(centre + half, 1.0)


def bootstrap_mean_interval(values, n_boot: int = 5000, seed: int = 0) -> tuple[float, float]:
    """95 % bootstrap interval of a mean (records resampled)."""
    v = np.asarray(values, dtype=float)
    pick = np.random.default_rng(seed).integers(0, len(v), size=(n_boot, len(v)))
    lo, hi = np.percentile(v[pick].mean(axis=1), [2.5, 97.5])
    return float(lo), float(hi)
