"""Unit tests of the src/ components on small synthetic inputs."""

import numpy as np
import pandas as pd
import pytest

from src import backtest, config, metrics, momentum, pipeline, proxies, reporting, strategies
from tests.conftest import make_panel


def _levels(values: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"A": values}, index=pd.period_range("2000-01", periods=len(values), freq="M"))


def _mom(values: dict[str, float]) -> pd.DataFrame:
    return pd.DataFrame([values], index=pd.period_range("2000-01", periods=1, freq="M"))


def test_13612u_matches_formula() -> None:
    tr = _levels([100.0 + 3 * i + (i % 5) for i in range(20)])
    m = momentum.momentum_13612u(tr)["A"]
    t = 15
    expected = np.mean([tr["A"].iloc[t] / tr["A"].iloc[t - k] - 1 for k in (1, 3, 6, 12)])
    assert m.iloc[t] == pytest.approx(expected)
    assert m.iloc[:12].isna().all()


def test_13612u_sign_follows_trend() -> None:
    up = momentum.momentum_13612u(_levels([100 * 1.01 ** i for i in range(24)]))["A"].iloc[-1]
    down = momentum.momentum_13612u(_levels([100 * 0.99 ** i for i in range(24)]))["A"].iloc[-1]
    assert up > 0 > down


def test_k25_paper_check_and_cutoffs() -> None:
    assert metrics.k25(0.20, 0.10) == pytest.approx(0.15)
    assert metrics.k25(0.20, 0.26) == 0.0
    assert metrics.k25(-0.01, 0.05) == 0.0


def test_max_drawdown_and_ulcer_index() -> None:
    eq = pd.Series([1.0, 1.2, 0.9, 1.0])
    assert metrics.max_drawdown(eq) == pytest.approx(0.25)
    assert metrics.ulcer_index(pd.Series([1.0, 1.0, 1.0])) == 0.0
    assert metrics.ulcer_index(eq) > 0


def test_effective_top_x_is_capped_at_nominal() -> None:
    assert strategies.effective_top_x(4, 8) == 4
    assert strategies.effective_top_x(4, 12) == 4
    assert strategies.effective_top_x(4, 3) == 2


def test_bad_canary_forces_full_cash_in_best_defensive_asset() -> None:
    mom = _mom({"A": 0.1, "B": 0.2, "C": 0.3, "D": 0.4, "BIL": 0.0, "IEF": 0.02, "TIP": -0.01})
    w, cf, bad = strategies.hybrid_weights(mom, ["A", "B", "C", "D"], ["BIL", "IEF"], "TIP", 2)
    assert w.iloc[0]["IEF"] == 1.0 and cf.iloc[0] == 1.0 and bad.iloc[0]
    w2, cf2, _ = strategies.hybrid_weights(mom, ["A", "B", "C", "D"], ["BIL", "IEF"], "TIP", 2, use_canary=False)
    assert w2.iloc[0][["C", "D"]].eq(0.5).all() and cf2.iloc[0] == 0.0


def test_absolute_momentum_replaces_bad_top_assets_by_cash() -> None:
    mom = _mom({"A": 0.1, "B": -0.2, "C": -0.3, "D": -0.4, "BIL": 0.01, "IEF": 0.0, "TIP": 0.05})
    w, cf, _ = strategies.hybrid_weights(mom, ["A", "B", "C", "D"], ["BIL", "IEF"], "TIP", 2)
    assert w.iloc[0]["A"] == 0.5 and w.iloc[0]["BIL"] == 0.5 and cf.iloc[0] == 0.5
    w2, cf2, _ = strategies.hybrid_weights(mom, ["A", "B", "C", "D"], ["BIL", "IEF"], "TIP", 2, use_abs=False)
    assert cf2.iloc[0] == 0.0 and w2.iloc[0][["A", "B"]].eq(0.5).all()


def test_cash_threshold_depends_on_universe_size() -> None:
    """Paper Sec. 2: Top4 slots become cash only with more than 8 bad of 12 assets, more than 4 bad of 8."""
    for n_assets, bad_needed in ((12, 9), (8, 5)):
        names = [f"X{i}" for i in range(n_assets)]
        for n_bad in (bad_needed - 1, bad_needed):
            values = {n: (0.1 + 0.01 * i if i >= n_bad else -0.1 - 0.01 * i) for i, n in enumerate(names)}
            values.update({"BIL": 0.0, "IEF": 0.0})
            _, cf, _ = strategies.hybrid_weights(_mom(values), names, ["BIL"], None, 4)
            assert (cf.iloc[0] > 0) == (n_bad >= bad_needed)


def test_backtest_return_timing_costs_and_turnover() -> None:
    idx = pd.period_range("2000-01", periods=4, freq="M")
    returns = pd.DataFrame({"A": [0.0, 0.10, 0.0, 0.0], "B": [0.0, 0.0, 0.10, 0.0]}, index=idx)
    weights = pd.DataFrame({"A": [1.0, 1.0, 0.0, 0.0], "B": [0.0, 0.0, 1.0, 1.0]}, index=idx)
    bt = backtest.run_backtest(returns, weights, pd.Series(0.0, index=idx), tc=0.001)
    assert bt.loc[idx[0], "ret"] == pytest.approx(0.10)  # signal at t earns the return of t+1
    assert bt.loc[idx[1], "ret"] == pytest.approx(0.0, abs=1e-12) or bt.loc[idx[1], "ret"] < 0.10
    assert bt.loc[idx[2], "turnover"] > 0.9  # full switch A -> B at the third signal month
    assert bt.loc[idx[2], "trade"] == 1.0 and bt.loc[idx[1], "trade"] == 0.0
    assert np.isnan(bt["ret"].iloc[-1])


def test_hybrid_pipeline_runs_and_cash_fraction_bounds(synthetic_panel: pd.DataFrame) -> None:
    run = pipeline.run_hybrid(synthetic_panel, config.SEL_O_8, config.SEL_D_HAA, "TIP", config.TOP_N_8)
    stats = run["stats"]
    assert list(stats.index) == list(config.PERIODS)
    assert stats["CF"].between(0, 1).all() and (stats["V"] > 0).all()
    assert np.allclose(run["weights"].sum(axis=1), 1.0)


def test_canary_only_cash_fraction_equals_bad_months_fraction(synthetic_panel: pd.DataFrame) -> None:
    run = pipeline.run_hybrid(synthetic_panel, config.SEL_O_8, config.SEL_D_HAA, "TIP", config.TOP_N_8, use_abs=False)
    table, _, _ = pipeline.tip_bad_table(synthetic_panel)
    assert run["stats"].loc["FS", "CF"] == pytest.approx(table.loc["FS", "bad_fraction"])


def test_hybrid_cash_is_union_of_both_mechanisms(synthetic_panel: pd.DataFrame) -> None:
    args = (synthetic_panel, config.SEL_O_8, config.SEL_D_HAA)
    hybrid = pipeline.run_hybrid(*args, "TIP", config.TOP_N_8)["stats"].loc["FS", "CF"]
    absolute = pipeline.run_hybrid(*args, None, config.TOP_N_8)["stats"].loc["FS", "CF"]
    canary = pipeline.run_hybrid(*args, "TIP", config.TOP_N_8, use_abs=False)["stats"].loc["FS", "CF"]
    assert max(absolute, canary) <= hybrid + 1e-12
    assert hybrid <= absolute + canary + 1e-12


def test_no_lookahead_future_data_does_not_change_past_weights() -> None:
    cols = config.SEL_O_8 + ["BIL", "TIP"]
    base = make_panel(cols, seed=3)
    altered = base.copy()
    altered.loc[pd.Period("2015-01", "M"):] *= 1.7
    args = (config.SEL_O_8, config.SEL_D_HAA, "TIP", config.TOP_N_8)
    w1 = pipeline.run_hybrid(base, *args)["weights"]
    w2 = pipeline.run_hybrid(altered, *args)["weights"]
    cut = pd.Period("2014-12", "M")
    pd.testing.assert_frame_equal(w1.loc[:cut - 1], w2.loc[:cut - 1])


def test_benchmark_6040_buy_and_hold_has_no_turnover(synthetic_panel: pd.DataFrame) -> None:
    bench = pipeline.run_benchmark_6040(synthetic_panel)
    assert bench["stats"]["TOver"].eq(0).all() and bench["stats"]["CF"].eq(0).all()


def test_baa_runs_on_synthetic_panel() -> None:
    cols = sorted(set(config.BAA_SEL_O + config.BAA_SEL_D + config.BAA_SEL_P) | {"BIL"})
    run = pipeline.run_baa(make_panel(cols, seed=5))
    assert run["stats"]["CF"].between(0, 1).all()


def test_par_bond_total_return_sign_and_carry() -> None:
    y = pd.Series([5.0, 5.0, 4.0, 6.0], index=pd.period_range("2000-01", periods=4, freq="M"))
    r = proxies.par_bond_total_return(y, 10.0)
    assert r.iloc[1] == pytest.approx(0.05 / 12, rel=0.05)
    assert r.iloc[2] > r.iloc[1] > r.iloc[3]


def test_verdict_thresholds() -> None:
    assert reporting.verdict("R", 0.105, 0.10) == "reproduced"
    assert reporting.verdict("R", 0.13, 0.10) == "partially reproduced"
    assert reporting.verdict("R", 0.20, 0.10) == "not reproduced"
    assert reporting.verdict("R", -0.05, 0.10) == "not reproduced"


def test_tips_proxy_price_beta_scales_only_the_price_component() -> None:
    idx = pd.period_range("2000-01", periods=80, freq="M")
    y = pd.Series(4.0 + np.linspace(0, 1, 80), index=idx)
    cpi = pd.Series(100.0 * 1.002 ** np.arange(80), index=idx)
    full = proxies.tips_total_return(y, cpi, 7.5, 12, price_beta=1.0)
    half = proxies.tips_total_return(y, cpi, 7.5, 12, price_beta=0.5)
    carry = y.shift(1) / 100.0 / 12.0
    price_part = proxies.par_bond_total_return(y, 7.5) - carry
    diff = (full - half).dropna()
    assert len(diff) > 0
    assert np.allclose(diff, 0.5 * price_part.loc[diff.index])
