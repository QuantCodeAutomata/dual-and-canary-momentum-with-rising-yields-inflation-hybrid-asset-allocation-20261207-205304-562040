"""Exp 1 - Top4 out of 12 vs Top4 out of 8 risky assets with absolute momentum only (paper Figs 1-2)."""

import logging

import pandas as pd

from src import config, pipeline, runner


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    panel, meta = runner.load_panel(config.SEL_O_12 + config.SEL_O_8)
    runs = {
        "fig1_top4_of_12": pipeline.run_hybrid(panel, config.SEL_O_12, config.SEL_D_CASH, None, config.TOP_N_12_DUAL),
        "fig2_top4_of_8": pipeline.run_hybrid(panel, config.SEL_O_8, config.SEL_D_CASH, None, config.TOP_N_8),
    }
    comparisons = [runner.save_strategy(name, run) for name, run in runs.items()]
    runner.save_panel_meta(meta, "exp1_data_sources.csv")
    cf = pd.DataFrame({name: run["stats"]["CF"] for name, run in runs.items()})
    cf.to_csv(runner.RESULTS_DIR / "exp1_cash_fraction.csv", index_label="period")
    print(pd.concat(comparisons).to_string())
    print(cf)


if __name__ == "__main__":
    main()
