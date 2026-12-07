"""Performance statistics of the paper's tables: R, D, V, K25, UPI, SR, CF, TOver, TrM.

Public signature
----------------
period_stats(bt, rf, start, stop) -> dict with keys R, D, V, K25, UPI, SR, CF, TOver, TrM
period_table(bt, rf, periods) -> DataFrame (rows: period names, columns: the statistics above)
"""

import numpy as np
import pandas as pd

STAT_COLUMNS = ["R", "D", "V", "K25", "UPI", "SR", "CF", "TOver", "TrM"]


def k25(r: float, d: float) -> float:
    """Keller ratio K25 = R (1 - 2D / (1 - 2D)) for R >= 0 and D <= 25%, else 0 (paper footnote 7)."""
    if r >= 0 and d <= 0.25:
        return r * (1.0 - 2.0 * d / (1.0 - 2.0 * d))
    return 0.0


def max_drawdown(equity: pd.Series) -> float:
    """Maximum drawdown (positive fraction) of a month-end equity curve."""
    return float((1.0 - equity / equity.cummax()).max())


def ulcer_index(equity: pd.Series) -> float:
    """Ulcer Index (Martin 1987): root mean square of the percentage drawdowns, in percent."""
    drawdown_pct = 100.0 * (equity / equity.cummax() - 1.0)
    return float(np.sqrt((drawdown_pct ** 2).mean()))


def period_stats(
    bt: pd.DataFrame, rf: pd.Series, start: str, stop: str,
) -> dict[str, float]:
    """Statistics for the period whose month-end equity points run from ``start`` to ``stop``.

    ``bt`` is the output of ``run_backtest`` (indexed by signal month); the return of signal
    month t is earned in t+1, so the period contains the returns of signal months
    start .. stop-1. ``rf`` is the monthly risk-free return (T-bill) indexed by the month in
    which it is earned. CF is the mean cash fraction over the signal months start .. stop
    inclusive; TOver is annual one-way turnover and TrM the number of months per year in
    which the target portfolio changed (both over the signals after ``start`` up to ``stop``).
    """
    s, e = pd.Period(start, "M"), pd.Period(stop, "M")
    signals = bt.loc[s:e]
    rets = bt.loc[s:e - 1, "ret"]
    assert rets.notna().all(), "missing returns in the period"
    n = len(rets)
    equity = pd.concat([pd.Series([1.0]), (1.0 + rets).cumprod().reset_index(drop=True)], ignore_index=True)
    years = n / 12.0
    r = float(equity.iloc[-1] ** (1.0 / years) - 1.0)
    d = max_drawdown(equity)
    v = float(rets.std(ddof=1) * np.sqrt(12.0))
    rf_m = rf.reindex(rets.index + 1)
    assert rf_m.notna().all(), "risk-free return missing"
    rf_cagr = float((1.0 + rf_m).prod() ** (1.0 / years) - 1.0)
    ui = ulcer_index(equity)
    excess = rets.to_numpy() - rf_m.to_numpy()
    sr = float(excess.mean() / rets.std(ddof=1) * np.sqrt(12.0)) if v > 0 else float("nan")
    trading = bt.loc[s + 1:e]
    return {
        "R": r, "D": d, "V": v, "K25": k25(r, d),
        "UPI": float(100.0 * (r - rf_cagr) / ui) if ui > 0 else float("nan"),
        "SR": sr,
        "CF": float(signals["cash_fraction"].mean()),
        "TOver": float(trading["turnover"].mean() * 12.0),
        "TrM": float(trading["trade"].mean() * 12.0),
    }


def period_table(bt: pd.DataFrame, rf: pd.Series, periods: dict[str, tuple[str, str]]) -> pd.DataFrame:
    """One row of ``period_stats`` per named period (rows: periods, columns: STAT_COLUMNS)."""
    rows = {name: period_stats(bt, rf, a, b) for name, (a, b) in periods.items()}
    return pd.DataFrame(rows).T[STAT_COLUMNS]
