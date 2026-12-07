"""Exp 5 - HAA robustness across risky-universe sizes: HAA-16 (Top8), HAA-12 (Top6), HAA-4 (Top2) (paper Figs 9-11)."""

import logging

import pandas as pd

from src import config, pipeline, runner

VARIANTS = {
    "fig9_haa_16": (config.SEL_O_16, config.TOP_N_16),
    "fig10_haa_12": (config.SEL_O_12, config.TOP_N_12),
    "fig11_haa_4": (config.SEL_O_4, config.TOP_N_4),
}


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    panel, meta = runner.load_panel(config.SEL_O_16 + config.SEL_O_4 + config.SEL_D_HAA + [config.CANARY_HAA])
    fs_rows, comparisons = {}, []
    for name, (offensive, top_x) in VARIANTS.items():
        run = pipeline.run_hybrid(panel, offensive, config.SEL_D_HAA, config.CANARY_HAA, top_x)
        comparisons.append(runner.save_strategy(name, run))
        fs_rows[name] = run["stats"].loc["FS"]
    fs = pd.DataFrame(fs_rows).T
    fs.to_csv(runner.RESULTS_DIR / "exp5_fs_summary.csv", index_label="strategy")
    runner.save_panel_meta(meta, "exp5_data_sources.csv")
    print(pd.concat(comparisons).to_string())
    print(fs)


if __name__ == "__main__":
    main()
