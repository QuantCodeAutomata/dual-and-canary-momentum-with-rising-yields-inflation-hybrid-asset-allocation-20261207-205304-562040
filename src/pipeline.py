"""Shared entry points that turn a total-return panel into backtest results and statistics.

Public signatures
-----------------
signal_months() -> PeriodIndex
run_hybrid(panel, offensive, defensive, canary, top_x, use_canary=True, use_abs=True, tc=config.TC, momentum_filter=None)
    -> dict(bt, weights, canary_bad, stats)
run_baa(panel, tc=config.TC) -> dict(bt, weights, stats)
run_benchmark_6040(panel) -> dict(bt, stats)
tip_bad_table(panel) -> (per-period table DataFrame, per-year bad-month counts Series, bad flags Series)
"""

import pandas as pd

from src import config, metrics, momentum, strategies
from src.backtest import buy_and_hold_60_40, run_backtest


def signal_months() -> pd.PeriodIndex:
    """Month-ends of the full sample Dec 1970 - Dec 2022 (paper Sec. 2)."""
    return pd.period_range(config.SIGNAL_START, config.SIGNAL_END, freq="M")


def monthly_returns(panel: pd.DataFrame) -> pd.DataFrame:
    """Monthly total returns of the panel (no forward filling)."""
    return panel.pct_change(fill_method=None)


def _finish(bt: pd.DataFrame, panel: pd.DataFrame) -> pd.DataFrame:
    """Period statistics with BIL as the risk-free asset."""
    rf = monthly_returns(panel)["BIL"]
    return metrics.period_table(bt, rf, config.PERIODS)


def run_hybrid(
    panel: pd.DataFrame, offensive: list[str], defensive: list[str], canary: str | None,
    top_x: int, use_canary: bool = True, use_abs: bool = True, tc: float = config.TC,
    momentum_filter: dict[str, pd.DataFrame] | None = None,
) -> dict:
    """HAA recipe (13612U on all universes, L=1) from panel to statistics.

    ``canary=None`` is the no-canary variant (NP=0); ``use_abs=False`` is the 'AM0' variant.
    ``momentum_filter`` maps an asset to a frame holding a replacement momentum column for
    that asset only (footnote 11: SMA10 instead of 13612U for the risky asset).
    """
    months = signal_months()
    mom = momentum.momentum_13612u(panel)
    for asset, frame in (momentum_filter or {}).items():
        mom[asset] = frame[asset]
    weights, cash_fraction, canary_bad = strategies.hybrid_weights(
        mom, offensive, defensive, canary, top_x, use_canary=use_canary, use_abs=use_abs, signal_months=months)
    bt = run_backtest(monthly_returns(panel), weights, cash_fraction, tc=tc)
    return {"bt": bt, "weights": weights, "canary_bad": canary_bad, "stats": _finish(bt, panel)}


def run_baa(panel: pd.DataFrame, tc: float = config.TC) -> dict:
    """BAA-Balanced with the Fig 8 parameters."""


    months = signal_months()
    weights, cash_fraction = strategies.baa_weights(
        panel, config.BAA_SEL_O, config.BAA_SEL_D, config.BAA_SEL_P, config.BAA_TOP_O, config.BAA_TOP_D,
        config.CASH_ASSET, config.BAA_SMA_MONTHS, config.BAA_OFFENSE_ABS_REPLACE, months)
    bt = run_backtest(monthly_returns(panel), weights, cash_fraction, tc=tc)
    return {"bt": bt, "weights": weights, "stats": _finish(bt, panel)}


def run_benchmark_6040(panel: pd.DataFrame, rebalance: bool = False, tc: float = config.TC) -> dict:
    """60/40 SPY/IEF benchmark (Fig 16): buy-and-hold by default, monthly rebalanced if ``rebalance``."""


    months = signal_months()
    returns = monthly_returns(panel)
    if rebalance:
        weights = pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=months)
        bt = run_backtest(returns, weights, pd.Series(0.0, index=months), tc=tc)
    else:
        bt = buy_and_hold_60_40(returns, months)
    return {"bt": bt, "stats": _finish(bt, panel)}


def tip_bad_table(panel: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Bad-canary (TIP 13612U momentum <= 0) statistics for the signal months."""
    mom = momentum.momentum_13612u(panel[["TIP"]])["TIP"].reindex(signal_months())
    bad = mom <= 0
    rows = {}
    for name, (a, b) in config.PERIODS.items():
        window = bad.loc[pd.Period(a, "M"):pd.Period(b, "M")]
        rows[name] = {"bad_months": int(window.sum()), "months": len(window), "bad_fraction": float(window.mean())}
    per_year = bad.groupby(bad.index.year).sum()
    return pd.DataFrame(rows).T, per_year[per_year > 0], bad
