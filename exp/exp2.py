"""Exp 2 - TIP canary: 13612U momentum, bad-signal frequency, link with yields (paper Sec. 3, Figs 3-5)."""

import logging

import matplotlib
import pandas as pd

from data import data_loader
from src import config, momentum, paper_targets, pipeline, runner

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def yield_plot(mom: pd.Series, bad: pd.Series, path: str) -> None:
    """Static chart: TIP momentum (bad months marked) against the 2y and 10y yields and the 2s10s spread."""
    y = data_loader.load_treasury_yields_monthly()
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 7), sharex=True)
    x = mom.index.to_timestamp()
    ax1.plot(x, 100 * mom.values, lw=0.8, label="TIP 13612U momentum (%)")
    ax1.scatter(x[bad.values], 100 * mom[bad].values, s=8, c="r", label="bad canary (<= 0)")
    ax1.axhline(0, c="k", lw=0.5)
    ax1.set_ylabel("Momentum (%)")
    ax1.set_title("TIP canary momentum and US Treasury yields")
    ax1.legend()
    ax2.plot(y.index.to_timestamp(), y["yield_2_year"], label="2y yield (%)")
    ax2.plot(y.index.to_timestamp(), y["yield_10_year"], label="10y yield (%)")
    ax2.plot(y.index.to_timestamp(), y["yield_10_year"] - y["yield_2_year"], label="2s10s spread (pp)")
    ax2.set_xlabel("Month-end")
    ax2.set_ylabel("Yield (%)")
    ax2.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    panel, meta = runner.load_panel([config.CANARY_HAA])
    table, per_year, bad = pipeline.tip_bad_table(panel)
    table["paper_bad_fraction"] = pd.Series(paper_targets.TIP_BAD_FRACTION)
    table.to_csv(runner.RESULTS_DIR / "exp2_tip_bad_months.csv", index_label="period")
    found, paper = set(per_year.index), set(paper_targets.TIP_BAD_YEARS)
    summary = pd.Series({
        "bad_months_fs": int(table.loc["FS", "bad_months"]), "paper_bad_months_fs": paper_targets.TIP_BAD_MONTHS_FS,
        "paper_years_found": len(found & paper), "paper_years": len(paper),
        "extra_years": ",".join(map(str, sorted(found - paper))), "missing_years": ",".join(map(str, sorted(paper - found)))})
    summary.to_csv(runner.RESULTS_DIR / "exp2_summary.csv", header=["value"], index_label="item")
    mom = momentum.momentum_13612u(panel[[config.CANARY_HAA]])[config.CANARY_HAA].reindex(pipeline.signal_months())
    yield_plot(mom, bad, str(runner.RESULTS_DIR / "exp2_tip_momentum_yields.png"))
    runner.save_panel_meta(meta, "exp2_data_sources.csv")
    print(table)
    print(per_year.to_string())
    print(summary)


if __name__ == "__main__":
    main()
