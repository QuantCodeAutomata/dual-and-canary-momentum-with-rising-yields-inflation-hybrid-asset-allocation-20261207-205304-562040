"""Exp 3 - HAA-Balanced (G8/T4), equity/drawdown vs 60/40, cash-fraction decomposition (paper Figs 6, 7, 16)."""

import logging

import pandas as pd

from src import config, pipeline, runner

HAA_ARGS = (config.SEL_O_8, config.SEL_D_HAA, config.CANARY_HAA, config.TOP_N_8)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    panel, meta = runner.load_panel(config.SEL_O_8 + config.SEL_D_HAA + [config.CANARY_HAA])
    haa = pipeline.run_hybrid(panel, *HAA_ARGS)
    absolute_only = pipeline.run_hybrid(panel, config.SEL_O_8, config.SEL_D_HAA, None, config.TOP_N_8)
    canary_only = pipeline.run_hybrid(panel, *HAA_ARGS, use_abs=False)
    bench = pipeline.run_benchmark_6040(panel)
    bench_rebalanced = pipeline.run_benchmark_6040(panel, rebalance=True)
    comparison = runner.save_strategy("fig6_haa_balanced", haa)
    runner.save_benchmark(bench, "fig16_bench_6040")
    bench_rebalanced["stats"].to_csv(runner.RESULTS_DIR / "fig16_bench_6040_rebalanced_stats.csv", index_label="period")
    absolute_only["stats"].to_csv(runner.RESULTS_DIR / "exp3_absolute_only_stats.csv", index_label="period")
    canary_only["stats"].to_csv(runner.RESULTS_DIR / "exp3_canary_only_stats.csv", index_label="period")
    cf_h, cf_a, cf_c = (r["stats"].loc["FS", "CF"] for r in (haa, absolute_only, canary_only))
    decomposition = pd.DataFrame({
        "replicated": {"CF_absolute_only": cf_a, "CF_canary_only": cf_c, "CF_hybrid": cf_h,
                       "overlap": cf_a + cf_c - cf_h, "canary_alone": cf_h - cf_a, "absolute_alone": cf_h - cf_c},
        "paper": {"CF_absolute_only": 0.060, "CF_canary_only": 0.134, "CF_hybrid": 0.167,
                  "overlap": 0.027, "canary_alone": 0.107, "absolute_alone": 0.033}})
    decomposition.to_csv(runner.RESULTS_DIR / "exp3_cf_decomposition.csv", index_label="item")
    runner.save_equity_plot({"HAA-Balanced": haa, "60/40 (SPY/IEF)": bench},
                            "fig7_haa_balanced_equity_drawdown.png", "HAA-Balanced vs 60/40 (SPY/IEF)")
    runner.save_panel_meta(meta, "exp3_data_sources.csv")
    print(comparison.to_string())
    print(decomposition)
    print(bench["stats"])


if __name__ == "__main__":
    main()
