"""Target-weight construction for HAA variants and BAA (month-end signals, no look-ahead).

Public signatures
-----------------
hybrid_weights(mom, offensive, defensive, canary, top_x, use_canary=True, use_abs=True)
    -> (weights: DataFrame[signal month x asset], cash_fraction: Series, canary_bad: Series)
baa_weights(tr, offensive, defensive, canary, top_o, top_d, cash_asset)
    -> (weights, cash_fraction)
"""

import math

import numpy as np
import pandas as pd

from src import momentum


def effective_top_x(top_x: int, n_available: int) -> int:
    """TopX = half of the risky universe; capped at the nominal TO when assets are not yet listed.

    With the full universe available this equals the paper's TO (= NO/2). Early in the
    sample some ETFs have no (proxy) history; then the Top half of the available assets is
    used, never more than the nominal TO.
    """
    return max(1, min(top_x, math.ceil(n_available / 2)))


def _rank_top(values: pd.Series, n: int) -> list[str]:
    """Names of the n largest values (ties broken by universe order, stable)."""
    order = sorted(range(len(values)), key=lambda i: (-values.iloc[i], i))
    return [values.index[i] for i in order[:n]]


def hybrid_weights(
    mom: pd.DataFrame, offensive: list[str], defensive: list[str], canary: str | None,
    top_x: int, use_canary: bool = True, use_abs: bool = True,
    signal_months: pd.PeriodIndex | None = None,
) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """HAA monthly recipe (paper Secs. 4 and 7).

    1. Best cash asset = defensive asset with the highest momentum (ND=2, TD=1).
    2. If ``use_canary`` and the canary's momentum is <= 0: 100% best cash asset.
    3. Else rank the offensive universe by momentum, take the TopX at 1/TopX each and, if
       ``use_abs``, replace every selected asset with momentum <= 0 by the best cash asset.

    ``mom`` holds one momentum value per asset and month-end. Returns the target weights
    per signal month, the cash fraction (weight placed in cash by the canary or by absolute
    momentum replacements) and a boolean series flagging bad-canary months.
    """
    months = mom.index if signal_months is None else signal_months
    assets = sorted(set(offensive) | set(defensive))
    weights = pd.DataFrame(0.0, index=months, columns=assets)
    cash_fraction = pd.Series(0.0, index=months)
    canary_bad = pd.Series(False, index=months)
    for t in months:
        m = mom.loc[t]
        cash = _rank_top(m[defensive], 1)[0]
        if not np.isfinite(m[defensive]).all():
            raise ValueError(f"defensive momentum missing at {t}")
        if canary is not None and not np.isfinite(m[canary]):
            raise ValueError(f"canary momentum missing at {t}")
        if canary is not None and m[canary] <= 0:
            canary_bad[t] = True
            if use_canary:
                weights.loc[t, cash] = 1.0
                cash_fraction[t] = 1.0
                continue
        available = [a for a in offensive if np.isfinite(m[a])]
        if not available:  # no risky asset has history yet (single-asset QQQ variant): hold cash
            weights.loc[t, cash] = 1.0
            cash_fraction[t] = 1.0
            continue
        x = effective_top_x(top_x, len(available))
        for asset in _rank_top(m[available], x):
            if use_abs and m[asset] <= 0:
                weights.loc[t, cash] += 1.0 / x
                cash_fraction[t] += 1.0 / x
            else:
                weights.loc[t, asset] += 1.0 / x
    return weights, cash_fraction, canary_bad


def baa_weights(
    tr: pd.DataFrame, offensive: list[str], defensive: list[str], canary: list[str],
    top_o: int, top_d: int, cash_asset: str, sma_months: int,
    offense_abs_replace: bool, signal_months: pd.PeriodIndex,
) -> tuple[pd.DataFrame, pd.Series]:
    """BAA-Balanced (paper Fig 8: B=1, L=12, LP=0).

    Canary universe is filtered with 13612W (LP=0); offensive and defensive universes with
    SMA(``sma_months``) (L=12). If any available canary asset has momentum <= 0 the strategy
    is in defensive mode: the defensive Top-``top_d`` is held at equal weights with every
    asset whose momentum is below that of ``cash_asset`` replaced by ``cash_asset``.
    Otherwise the offensive Top-``top_o`` is held at equal weights; with
    ``offense_abs_replace`` an offensive asset with momentum below the cash asset's is
    replaced by the defensive selection. The cash fraction is 1 in defensive mode and the
    replaced share of the offensive Top-``top_o`` otherwise.
    """
    fast = momentum.momentum_13612w(tr[canary])
    slow = momentum.momentum_sma(tr, sma_months)
    assets = sorted(set(offensive) | set(defensive))
    weights = pd.DataFrame(0.0, index=signal_months, columns=assets)
    cash_fraction = pd.Series(0.0, index=signal_months)
    for t in signal_months:
        s = slow.loc[t]
        d_avail = [a for a in defensive if np.isfinite(s[a])]
        picked = _rank_top(s[d_avail], top_d)
        defensive_mix = {a: 0.0 for a in picked}
        for a in picked:
            target = cash_asset if s[a] < s[cash_asset] else a
            defensive_mix[target] = defensive_mix.get(target, 0.0) + 1.0 / top_d
        canary_vals = fast.loc[t].dropna()
        assert len(canary_vals) > 0, f"no canary data at {t}"
        if (canary_vals <= 0).any():
            for a, w in defensive_mix.items():
                weights.loc[t, a] += w
            cash_fraction[t] = 1.0
            continue
        o_avail = [a for a in offensive if np.isfinite(s[a])]
        x = effective_top_x(top_o, len(o_avail))
        for asset in _rank_top(s[o_avail], x):
            if offense_abs_replace and s[asset] < s[cash_asset]:
                for a, w in defensive_mix.items():
                    weights.loc[t, a] += w / x
                cash_fraction[t] += 1.0 / x
            else:
                weights.loc[t, asset] += 1.0 / x
    return weights, cash_fraction
