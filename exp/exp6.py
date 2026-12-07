"""Exp 6 - HAA-Simple (SPY only) and the crash-protection ablation (paper Figs 12-15, footnotes 9-11)."""

import logging

import pandas as pd

from src import config, momentum, pipeline, runner

SIMPLE = (["SPY"], config.SEL_D_HAA, config.CANARY_HAA, config.TOP_N_1)


def optional_variants(panel: pd.DataFrame) -> dict[str, dict]:
    """HAA-2, HAA-1 with SMA10 instead of 13612U, and HAA-1 with QQQ (footnotes 9-11)."""
    sma = {"SPY": momentum.momentum_sma(panel[["SPY"]], config.SMA_MONTHS_SIMPLE)}
    return {
        "haa2_spy_ief": pipeline.run_hybrid(panel, config.SEL_O_HAA2, config.SEL_D_HAA, config.CANARY_HAA, config.TOP_N_1),
        "haa1_sma10": pipeline.run_hybrid(panel, *SIMPLE, momentum_filter=sma),
        "haa1_qqq": pipeline.run_hybrid(panel, config.SEL_O_QQQ, config.SEL_D_HAA, config.CANARY_HAA, config.TOP_N_1),
    }


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    panel, meta = runner.load_panel(["SPY", "QQQ", "IEF", "BIL", config.CANARY_HAA])
    hybrid = pipeline.run_hybrid(panel, *SIMPLE)
    no_canary = pipeline.run_hybrid(panel, ["SPY"], config.SEL_D_HAA, None, config.TOP_N_1)
    canary_only = pipeline.run_hybrid(panel, *SIMPLE, use_abs=False)
    bench = pipeline.run_benchmark_6040(panel)
    comparisons = [runner.save_strategy("fig12_haa_simple", hybrid), runner.save_strategy("fig14_no_canary", no_canary),
                   runner.save_strategy("fig15_canary_only", canary_only)]
    runner.save_benchmark(bench, "fig16_bench_6040_exp6")
    cf_h, cf_a, cf_c = (r["stats"].loc["FS", "CF"] for r in (hybrid, no_canary, canary_only))
    overlap = cf_a + cf_c - cf_h
    decomposition = pd.DataFrame({
        "replicated": {"CF_hybrid": cf_h, "CF_absolute_only": cf_a, "CF_canary_only": cf_c,
                       "overlap": overlap, "net_absolute_contribution": cf_h - cf_c - overlap},
        "paper": {"CF_hybrid": 0.298, "CF_absolute_only": 0.208, "CF_canary_only": 0.134,
                  "overlap": 0.044, "net_absolute_contribution": 0.120}})
    decomposition.to_csv(runner.RESULTS_DIR / "exp6_cf_decomposition.csv", index_label="item")
    variants = optional_variants(panel)
    fs = pd.DataFrame({name: run["stats"].loc["FS"] for name, run in variants.items()}).T
    fs.to_csv(runner.RESULTS_DIR / "exp6_optional_variants_fs.csv", index_label="variant")
    drawdown_month = canary_only["bt"]["ret"].dropna()
    equity = (1 + drawdown_month).cumprod()
    worst = (equity / equity.cummax() - 1).idxmin() + 1
    pd.Series({"canary_only_max_drawdown_month": str(worst)}).to_csv(
        runner.RESULTS_DIR / "exp6_canary_only_worst_month.csv", header=["value"], index_label="item")
    runner.save_equity_plot({"HAA-Simple": hybrid, "60/40 (SPY/IEF)": bench},
                            "fig13_haa_simple_equity_drawdown.png", "HAA-Simple vs 60/40 (SPY/IEF)")
    runner.save_panel_meta(meta, "exp6_data_sources.csv")
    print(pd.concat(comparisons).to_string())
    print(decomposition)
    print(fs)
    print(worst)


if __name__ == "__main__":
    main()
