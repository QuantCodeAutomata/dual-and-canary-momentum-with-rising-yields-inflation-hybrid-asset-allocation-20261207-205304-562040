"""Pre-inception total-return proxies and splicing onto live ETF histories.

The paper extends the ETFs backwards with index data "adjusted for fees etc by ETF
calibration" (Sec. 2, footnote 3) without naming the indices. Here every ETF's live
history is extended backwards with returns of the best available proxy:
 * Treasury ETFs / T-bills: constant-maturity par-bond total returns from CMT yields;
 * TIP: synthetic inflation-protected bond (nominal par-bond price moves, real carry, CPI accrual);
 * equities, commodities, real estate, credit: Yahoo Finance indices or long-history funds.
All functions work on monthly series indexed by ``pd.PeriodIndex(freq="M")``.
"""

import numpy as np
import pandas as pd

from src import config

YAHOO_SYMBOLS = [
    "^GSPC", "VFINX", "^NDX", "^IXIC", "^RUT", "VIVAX", "VEURX", "^N225", "VEIEX",
    "VTMGX", "VWIGX", "VGSIX", "FRESX", "^SPGSCI", "GC=F", "VWESX", "VWEHX", "VBMFX",
    "^IRX", "VIPSX",
]


def par_bond_total_return(yield_pct: pd.Series, maturity_years: float) -> pd.Series:
    """Monthly total return of a constant-maturity par bond (semi-annual compounding).

    The bond is bought at par at the previous month-end (coupon = previous yield) and
    valued one month later at the new yield with ``maturity_years - 1/12`` remaining.
    ``yield_pct`` is in percent; returns are NaN where either month-end yield is missing.
    """
    assert maturity_years > 1 / 12
    y1 = yield_pct / 100.0
    y0 = y1.shift(1)
    periods = 2.0 * (maturity_years - 1.0 / 12.0)
    y_safe = y1.where(y1.abs() > 1e-8, 1e-8)
    v_n = (1.0 + y_safe / 2.0) ** (-periods)
    annuity = (1.0 - v_n) / (y_safe / 2.0)
    price = (y0 / 2.0) * annuity + v_n
    return price - 1.0 + y0 / 12.0


def bill_total_return(yield_pct: pd.Series) -> pd.Series:
    """Monthly return of rolling T-bills: the previous month-end yield accrues for one month."""
    return yield_pct.shift(1) / 100.0 / 12.0


def tips_total_return(
    nominal_yield_pct: pd.Series, cpi: pd.Series, maturity_years: float, expected_inflation_months: int,
    price_beta: float = 1.0,
) -> pd.Series:
    """Synthetic TIPS total return: nominal par-bond return with breakeven inflation held stable.

    Price changes follow the nominal yield scaled by ``price_beta`` (real yield changes are
    smaller than nominal ones; beta is calibrated on the live TIP ETF),
    the coupon accrues in real terms (nominal carry minus expected inflation, the trailing
    ``expected_inflation_months`` CPI trend) and realised CPI inflation is added each month.
    The paper does not give the construction of its pre-2003 TIP series.
    """
    cpi = cpi.reindex(nominal_yield_pct.index.union(cpi.index)).sort_index()
    nominal = par_bond_total_return(nominal_yield_pct, maturity_years)
    monthly_inflation = cpi.pct_change(fill_method=None).reindex(nominal.index)
    n = expected_inflation_months
    expected = ((cpi / cpi.shift(n)) ** (1.0 / n) - 1.0).reindex(nominal.index)
    carry = nominal_yield_pct.shift(1) / 100.0 / 12.0
    return price_beta * (nominal - carry) + carry - expected + monthly_inflation


def level_returns(levels: pd.Series) -> pd.Series:
    """Month-over-month returns of a level series (NaN where a level is missing)."""
    return levels.pct_change(fill_method=None)


def estimate_dividend_ratio(
    total_return_levels: pd.Series, price_levels: pd.Series, yield_pct: pd.Series
) -> float:
    """Ratio k in (TR return - price return) = k * yield/12 (OLS through the origin).

    Calibrates the dividend yield of a price-only equity index to the 10y Treasury yield
    on the months where a total-return series exists.
    """
    gap = (level_returns(total_return_levels) - level_returns(price_levels)).dropna()
    regressor = (yield_pct.shift(1) / 100.0 / 12.0).reindex(gap.index)
    mask = regressor.notna()
    gap, regressor = gap[mask], regressor[mask]
    assert len(gap) > 24, "too few overlapping months to calibrate the dividend yield"
    return float((gap * regressor).sum() / (regressor ** 2).sum())


def splice_returns(*sources: pd.Series) -> pd.Series:
    """Combine return series in priority order (first non-NaN wins per month)."""
    combined = sources[0]
    for source in sources[1:]:
        combined = combined.combine_first(source)
    return combined.sort_index()


def splice_with_proxy(live_levels: pd.Series, proxy_returns_: pd.Series) -> pd.Series:
    """Total-return level series: live levels, extended backwards by chained proxy returns.

    Before the first live month t0 the level at t-1 is level_t / (1 + proxy_return_t); the
    chain stops at the first month without a proxy return. Live levels are never altered.
    """
    live = live_levels.dropna()
    if live.empty:
        raise ValueError("no live history to splice onto")
    t0 = live.index.min()
    out = {p: v for p, v in live.items()}
    level, month = live.loc[t0], t0
    while True:
        r = proxy_returns_.get(month, np.nan)
        if not np.isfinite(r) or r <= -1.0:
            break
        level = level / (1.0 + r)
        month = month - 1
        out[month] = level
    return pd.Series(out).sort_index()


def _equity_with_dividends(price: pd.Series, y10: pd.Series, k: float) -> pd.Series:
    """Price-index returns plus an accrued dividend yield k * y10 / 12."""
    return level_returns(price) + k * y10.shift(1) / 100.0 / 12.0


def proxy_returns(
    asset: str, yields: pd.DataFrame, cpi: pd.Series, yahoo: pd.DataFrame
) -> tuple[pd.Series, str]:
    """Pre-inception monthly return series for ``asset`` and a short description.

    ``yields``: monthly Treasury CMT yields in percent (Massive); ``cpi``: monthly CPI level;
    ``yahoo``: monthly closes of ``YAHOO_SYMBOLS``. Returns an empty series when no
    pre-inception history is available for the asset.
    """
    y5, y10, y30 = (yields[c] for c in ("yield_5_year", "yield_10_year", "yield_30_year"))
    y_mid = (y5 + y10) / 2.0
    fund = lambda s: level_returns(yahoo[s])  # noqa: E731

    if asset == "SPY":
        k = estimate_dividend_ratio(yahoo["VFINX"], yahoo["^GSPC"], y10)
        return (splice_returns(fund("VFINX"), _equity_with_dividends(yahoo["^GSPC"], y10, k)),
                f"VFINX fund (1980-), S&P 500 price index + dividend yield {k:.2f} x 10y yield")
    if asset == "QQQ":
        return (splice_returns(fund("^NDX"), fund("^IXIC")),
                "Nasdaq-100 price index (1985-), Nasdaq Composite price index (1971-)")
    if asset == "IWM":
        return fund("^RUT"), "Russell 2000 price index (1987-)"
    if asset == "IWD":
        return fund("VIVAX"), "Vanguard Value Index fund (1992-)"
    if asset == "VGK":
        return fund("VEURX"), "Vanguard Europe Index fund (1990-)"
    if asset == "EWJ":
        return fund("^N225"), "Nikkei 225 price index in JPY (1965-)"
    if asset == "VWO":
        return fund("VEIEX"), "Vanguard Emerging Markets Index fund (1994-)"
    if asset == "VEA":
        return (splice_returns(fund("VTMGX"), fund("VWIGX")),
                "Vanguard Developed Markets fund (1999-), Vanguard International Growth fund (1981-)")
    if asset == "VNQ":
        return (splice_returns(fund("VGSIX"), fund("FRESX")),
                "Vanguard REIT fund (1996-), Fidelity Real Estate fund (1986-)")
    if asset == "DBC":
        return (level_returns(yahoo["^SPGSCI"]) + bill_total_return(yahoo["^IRX"]),
                "S&P GSCI price index + T-bill return (1984-)")
    if asset == "GLD":
        return fund("GC=F"), "COMEX gold futures (2000-)"
    if asset == "IEF":
        return par_bond_total_return(y_mid, config.MATURITY_IEF), "par bond on mean of 5y/10y CMT yield"
    if asset == "TLT":
        return (splice_returns(par_bond_total_return(y30, config.MATURITY_TLT),
                               par_bond_total_return(y10, config.MATURITY_TLT)),
                "par bond on 30y CMT yield (1977-), 10y CMT yield before")
    if asset == "LQD":
        return (splice_returns(fund("VWESX"), par_bond_total_return(y10, config.MATURITY_LQD)),
                "Vanguard Long-Term Investment-Grade fund (1980-), 10y par bond before")
    if asset == "HYG":
        return fund("VWEHX"), "Vanguard High-Yield Corporate fund (1980-)"
    if asset == "BND":
        return (splice_returns(fund("VBMFX"), par_bond_total_return(y5, config.MATURITY_BND)),
                "Vanguard Total Bond Market fund (1987-), 5y par bond before")
    if asset == "BIL":
        return bill_total_return(yahoo["^IRX"]), "rolling 13-week T-bill (^IRX yield)"
    if asset == "TIP":
        return (splice_returns(fund("VIPSX"),
                               tips_total_return(y10, cpi, config.MATURITY_TIP, config.EXPECTED_INFLATION_MONTHS,
                                                 config.TIPS_PRICE_BETA)),
                "Vanguard Inflation-Protected Securities fund (2000-), synthetic TIPS before: "
                "scaled 7.5y nominal par-bond price change + real carry + CPI")
    if asset in ("SCZ", "REM"):
        return pd.Series(dtype=float), "no pre-inception proxy available"
    raise KeyError(f"unknown asset {asset}")
