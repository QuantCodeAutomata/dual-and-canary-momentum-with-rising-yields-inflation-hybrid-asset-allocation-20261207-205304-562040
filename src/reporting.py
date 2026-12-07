"""Comparison of replicated statistics with the paper's tables, verdicts and static plots."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from src import paper_targets  # noqa: E402

REPRODUCED_REL_TOL = 0.10  # within 10% of the paper's value (same sign)
MATERIAL_REL_TOL = 0.50  # more than 50% away is "not reproduced"
RELATIVE_COLUMNS = ["R", "D", "V", "K25", "UPI", "SR", "CF", "TOver", "TrM"]
ROUNDING = {"R": 5e-4, "D": 5e-4, "V": 5e-4, "K25": 5e-4, "CF": 5e-4, "UPI": 5e-3, "SR": 5e-3, "TOver": 5e-3, "TrM": 5e-2}


def verdict(column: str, ours: float, paper: float) -> str:
    """'reproduced' (within 10% or the paper's rounding, same sign), 'not reproduced' (opposite
    sign or >50% away) or 'partially reproduced'."""
    diff = abs(ours - paper)
    if diff <= max(REPRODUCED_REL_TOL * abs(paper), ROUNDING[column]):
        return "reproduced"
    if paper != 0 and ours * paper < 0:
        return "not reproduced"
    if diff > max(MATERIAL_REL_TOL * abs(paper), ROUNDING[column]):
        return "not reproduced"
    return "partially reproduced"


def compare_to_paper(stats: pd.DataFrame, name: str) -> pd.DataFrame:
    """Long table (period, metric, replicated, paper, verdict) for strategy ``name``."""
    rows = []
    for period, targets in paper_targets.TARGETS[name].items():
        targets = dict(targets)
        if period == "FS" and name in paper_targets.FS_TURNOVER:
            targets["TOver"], targets["TrM"] = paper_targets.FS_TURNOVER[name]
        for metric, paper in targets.items():
            ours = float(stats.loc[period, metric])
            rows.append({"strategy": name, "period": period, "metric": metric, "replicated": ours,
                         "paper": paper, "verdict": verdict(metric, ours, paper)})
    return pd.DataFrame(rows)


def verdict_counts(comparison: pd.DataFrame) -> pd.DataFrame:
    """Number of metrics per verdict for each strategy."""
    return comparison.groupby(["strategy", "verdict"]).size().unstack(fill_value=0)


def equity_drawdown_plot(curves: dict[str, pd.Series], path: str, title: str) -> None:
    """Static log-equity and drawdown chart (paper Figs 7 and 13) for equity curves by label."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
    for label, eq in curves.items():
        x = eq.index.to_timestamp()
        ax1.plot(x, eq.values, label=label)
        ax2.plot(x, 100 * (eq / eq.cummax() - 1), label=label)
    ax1.set_yscale("log")
    ax1.set_ylabel("Equity (log scale, start = 1)")
    ax1.set_title(title)
    ax1.legend()
    ax2.set_ylabel("Drawdown (%)")
    ax2.set_xlabel("Month-end")
    ax2.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def equity_curve(ret: pd.Series) -> pd.Series:
    """Month-end equity (start 1 at the first signal month) from the monthly returns of ``run_backtest``."""
    r = ret.dropna()
    eq = (1.0 + r).cumprod()
    eq.index = eq.index + 1
    return pd.concat([pd.Series([1.0], index=[r.index[0]]), eq])
