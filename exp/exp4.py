"""Exp 4 - BAA-Balanced (G12/T6) as the comparison for HAA-Balanced (paper Fig 8, Fig 17)."""

import logging

from src import config, pipeline, runner


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    assets = sorted(set(config.BAA_SEL_O + config.BAA_SEL_D + config.BAA_SEL_P))
    panel, meta = runner.load_panel(assets + config.SEL_O_8 + [config.CANARY_HAA])
    baa = pipeline.run_baa(panel)
    haa = pipeline.run_hybrid(panel, config.SEL_O_8, config.SEL_D_HAA, config.CANARY_HAA, config.TOP_N_8)
    comparison = runner.save_strategy("fig8_baa_balanced", baa)
    haa["stats"].to_csv(runner.RESULTS_DIR / "exp4_haa_balanced_stats.csv", index_label="period")
    runner.save_panel_meta(meta, "exp4_data_sources.csv")
    print(comparison.to_string())
    print(haa["stats"])


if __name__ == "__main__":
    main()
