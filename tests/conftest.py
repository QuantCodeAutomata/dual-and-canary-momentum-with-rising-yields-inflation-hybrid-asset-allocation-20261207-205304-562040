"""Shared fixtures: synthetic monthly total-return panels and a cached reduced market-data slice."""

import os

import numpy as np
import pandas as pd
import pytest
from dotenv import load_dotenv

from src import config

load_dotenv()
MARKET_DATA_ASSETS = ["SPY", "IEF", "TIP"]


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    if os.environ.get("DATALOADER_API_KEY"):
        return
    skip = pytest.mark.skip(reason="DATALOADER_API_KEY is not set")
    for item in items:
        if "market_data" in item.keywords:
            item.add_marker(skip)


def make_panel(columns: list[str], seed: int = 0, drift: float = 0.005, vol: float = 0.03) -> pd.DataFrame:
    """Synthetic total-return levels over Dec 1969 - Dec 2022 (month-end PeriodIndex)."""
    rng = np.random.default_rng(seed)
    idx = pd.period_range("1969-12", "2022-12", freq="M")
    rets = rng.normal(drift, vol, size=(len(idx), len(columns)))
    rets[0] = 0.0
    return pd.DataFrame(100.0 * np.cumprod(1.0 + rets, axis=0), index=idx, columns=columns)


@pytest.fixture(scope="session")
def synthetic_panel() -> pd.DataFrame:
    return make_panel(config.SEL_O_8 + ["BIL", "TIP"])


@pytest.fixture(scope="session")
def market_panel(request: pytest.FixtureRequest) -> pd.DataFrame:
    """Reduced real-data slice (SPY, IEF, TIP, BIL) loaded once through data/data_loader.py and cached."""
    from data import data_loader
    cache = request.config.cache.mkdir("market_panel") / "panel.pkl"
    if cache.exists():
        return pd.read_pickle(cache)
    panel, _ = data_loader.load_total_return_panel(sorted(set(MARKET_DATA_ASSETS) | {"BIL"}))
    panel.to_pickle(cache)
    return panel
