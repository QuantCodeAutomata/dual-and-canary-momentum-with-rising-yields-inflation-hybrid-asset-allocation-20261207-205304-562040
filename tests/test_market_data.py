"""Properties of the paper's strategies on a reduced real-data slice (SPY, IEF, TIP, BIL)."""

import pandas as pd
import pytest

from src import config, momentum, pipeline

pytestmark = pytest.mark.market_data


def test_panel_covers_sample_and_is_positive(market_panel: pd.DataFrame) -> None:
    assert market_panel.index[0] <= pd.Period("1969-12", "M") and market_panel.index[-1] >= pd.Period("2022-12", "M")
    assert (market_panel.dropna() > 0).all().all()


def test_tip_canary_is_bad_in_2022_and_fraction_is_moderate(market_panel: pd.DataFrame) -> None:
    table, per_year, _ = pipeline.tip_bad_table(market_panel)
    assert table.loc["R1", "bad_fraction"] > 0.7  # paper: 84.6% over Dec 21 - Dec 22
    assert 2022 in per_year.index
    assert 0.05 < table.loc["FS", "bad_fraction"] < 0.25  # paper: 13.4%


def test_haa_simple_limits_drawdown(market_panel: pd.DataFrame) -> None:
    run = pipeline.run_hybrid(market_panel, ["SPY"], config.SEL_D_HAA, config.CANARY_HAA, config.TOP_N_1)
    assert run["stats"].loc["FS", "D"] < 0.30
    assert momentum.momentum_13612u(market_panel[["SPY"]]).notna().any().any()
