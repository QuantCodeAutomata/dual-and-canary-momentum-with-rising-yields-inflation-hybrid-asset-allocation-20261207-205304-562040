"""Monthly rebalancing backtest with one-way transaction costs and bookkeeping."""

import numpy as np
import pandas as pd

from src import config

WEIGHT_TOLERANCE = 1e-9  # weights closer than this are unchanged (numerical, not a paper parameter)


def run_backtest(
    asset_returns: pd.DataFrame, weights: pd.DataFrame, cash_fraction: pd.Series,
    tc: float = config.TC,
) -> pd.DataFrame:
    """Hold the target ``weights`` set at month-end t during month t+1 and rebalance fully.

    ``weights`` (rows: signal months, columns: assets, rows sum to 1) and ``cash_fraction``
    are indexed by signal month. Returns a frame indexed by signal month with columns
    ``ret`` (net return of the month after the signal; NaN for the last signal month),
    ``turnover`` (one-way: half of the sum of absolute trades needed to go from the drifted
    previous portfolio to the target), ``cost``, ``trade`` (1 if the target portfolio
    differs from the previous target) and ``cash_fraction``. The initial purchase is free.
    """
    assert weights.index.equals(cash_fraction.index)
    assert np.allclose(weights.sum(axis=1), 1.0), "weights must sum to one"
    assert (weights.fillna(0) >= -1e-12).all().all(), "long-only weights expected"
    forward = asset_returns.reindex(weights.index + 1)
    forward.index = weights.index
    forward = forward.reindex(columns=weights.columns)
    out = pd.DataFrame(index=weights.index, columns=["ret", "turnover", "cost", "trade", "cash_fraction"], dtype=float)
    out["cash_fraction"] = cash_fraction
    prev_drifted, prev_target = None, None
    for t in weights.index:
        target = weights.loc[t].fillna(0.0).to_numpy()
        if prev_drifted is None:
            trades = np.zeros_like(target)
            out.loc[t, "trade"] = 0.0
        else:
            trades = target - prev_drifted
            out.loc[t, "trade"] = float(np.abs(target - prev_target).max() > WEIGHT_TOLERANCE)
        out.loc[t, "turnover"] = 0.5 * np.abs(trades).sum()
        out.loc[t, "cost"] = tc * np.abs(trades).sum()
        r = forward.loc[t].to_numpy()
        held = target > 0
        if np.isnan(r[held]).any():
            if t == weights.index[-1]:
                continue
            raise ValueError(f"held asset has no return in month after {t}")
        gross = float((target * np.nan_to_num(r)).sum())
        out.loc[t, "ret"] = (1.0 - out.loc[t, "cost"]) * (1.0 + gross) - 1.0
        prev_drifted = target * (1.0 + np.nan_to_num(r)) / (1.0 + gross)
        prev_target = target
    return out


def buy_and_hold_60_40(
    asset_returns: pd.DataFrame, signal_months: pd.PeriodIndex, risky: str = "SPY",
    safe: str = "IEF", risky_weight: float = 0.6,
) -> pd.DataFrame:
    """Benchmark of Fig 16: 60/40 bought at the first signal month and never rebalanced (no costs)."""
    r = asset_returns[[risky, safe]].reindex(signal_months + 1)
    r.index = signal_months
    value = pd.DataFrame(index=signal_months, columns=[risky, safe], dtype=float)
    holdings = np.array([risky_weight, 1.0 - risky_weight])
    ret = pd.Series(index=signal_months, dtype=float)
    for t in signal_months:
        total = holdings.sum()
        if r.loc[t].isna().any():
            ret[t] = np.nan
            continue
        holdings = holdings * (1.0 + r.loc[t].to_numpy())
        ret[t] = holdings.sum() / total - 1.0
    return pd.DataFrame({"ret": ret, "turnover": 0.0, "cost": 0.0, "trade": 0.0, "cash_fraction": 0.0})
