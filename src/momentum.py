"""Momentum filters on monthly total-return index panels (rows: month periods)."""

import pandas as pd

LOOKBACKS = (1, 3, 6, 12)  # months used by the 13612 filters (paper Sec. 4, footnote 6)
WEIGHTS_13612W = (12, 4, 2, 1)  # annualisation weights of the 13612W filter (paper Sec. 4, footnote 6)


def momentum_13612u(tr: pd.DataFrame) -> pd.DataFrame:
    """13612U (L=1): unweighted mean of the 1, 3, 6 and 12-month total returns."""
    return sum(tr / tr.shift(k) - 1.0 for k in LOOKBACKS) / len(LOOKBACKS)


def momentum_13612w(tr: pd.DataFrame) -> pd.DataFrame:
    """13612W (L=0): average of the annualised 1, 3, 6, 12-month returns (weights 12, 4, 2, 1)."""
    parts = [w * (tr / tr.shift(k) - 1.0) for w, k in zip(WEIGHTS_13612W, LOOKBACKS)]
    return sum(parts) / len(LOOKBACKS)


def momentum_sma(tr: pd.DataFrame, months: int) -> pd.DataFrame:
    """SMA(n) filter: price relative to the mean of the last n+1 month-end prices (max lag n)."""
    sma = sum(tr.shift(k) for k in range(months + 1)) / (months + 1)
    return tr / sma - 1.0
