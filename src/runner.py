"""Shared helpers for the experiment scripts: panel loading, saving aggregate tables and comparisons.

Public signatures
-----------------
load_panel(assets) -> (panel, meta)
save_strategy(name, run, results_dir=RESULTS_DIR) -> DataFrame  # period statistics + paper comparison
save_panel_meta(meta, filename, results_dir=RESULTS_DIR) -> None  # per-asset proxy / source table
"""

import logging
from pathlib import Path

import pandas as pd

from data import data_loader
from src import reporting

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"
LOG = logging.getLogger("haa")


def load_panel(assets: list[str]) -> tuple[pd.DataFrame, dict]:
    """Total-return panel for ``assets`` plus BIL (risk-free asset of the statistics); logs the realised sample."""
    wanted = sorted(set(assets) | {"BIL"})
    panel, meta = data_loader.load_total_return_panel(wanted)
    LOG.info("panel: %d months %s..%s, %d assets", len(panel), panel.index[0], panel.index[-1], panel.shape[1])
    return panel, meta


def save_strategy(name: str, run: dict, results_dir: Path = RESULTS_DIR) -> pd.DataFrame:
    """Write ``<name>_stats.csv`` (rows: periods) and ``<name>_comparison.csv`` (vs the paper); return the comparison."""
    results_dir.mkdir(exist_ok=True)
    run["stats"].to_csv(results_dir / f"{name}_stats.csv", index_label="period")
    comparison = reporting.compare_to_paper(run["stats"], name)
    comparison.to_csv(results_dir / f"{name}_comparison.csv", index=False)
    return comparison


def save_panel_meta(meta: dict, filename: str, results_dir: Path = RESULTS_DIR) -> None:
    """Per-asset table of the first live month, first month with proxy history, proxy, live source and Dataloader ``data_source``."""
    table = pd.DataFrame(meta["assets"]).T
    sources = {d["ticker"]: d.get("data_source") for d in meta["ticker_details"]}
    table["dataloader_data_source"] = pd.Series(sources)
    table.to_csv(results_dir / filename, index_label="asset")


def save_benchmark(run: dict, name: str, results_dir: Path = RESULTS_DIR) -> pd.DataFrame:
    """Save the 60/40 statistics and their comparison with Fig 16 (R and D per period; V, K25, UPI, SR for FS)."""
    from src import paper_targets
    run["stats"].to_csv(results_dir / f"{name}_stats.csv", index_label="period")
    rows = [{"strategy": name, "period": p, "metric": m, "replicated": float(run["stats"].loc[p, m]), "paper": v,
             "verdict": reporting.verdict(m, float(run["stats"].loc[p, m]), v)}
            for p, targets in paper_targets.BENCH_6040.items() for m, v in targets.items()]
    table = pd.DataFrame(rows)
    table.to_csv(results_dir / f"{name}_comparison.csv", index=False)
    return table


def save_equity_plot(curves_from_runs: dict[str, dict], filename: str, title: str,
                     results_dir: Path = RESULTS_DIR) -> None:
    """Static log-equity and drawdown chart of the runs' monthly returns (paper Figs 7, 13)."""
    curves = {label: reporting.equity_curve(run["bt"]["ret"]) for label, run in curves_from_runs.items()}
    reporting.equity_drawdown_plot(curves, str(results_dir / filename), title)
