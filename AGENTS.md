# Guide for coding agents

Implements the strategies of Keller & Keuning, *Dual and Canary Momentum with Rising Yields/Inflation: Hybrid Asset
Allocation (HAA)* (2023); see README.md for the experiment list.

## Layout
* `src/` flat modules: `config.py` (all parameters, module-level variables), `momentum.py`, `strategies.py`,
  `pipeline.py` (`run_hybrid`, `run_baa`, `run_benchmark_6040`, `tip_bad_table`), `backtest.py`, `metrics.py`,
  `proxies.py`, `reporting.py`, `paper_targets.py`, `runner.py` (`load_panel`, result saving).
* `data/data_loader.py` is the only place that loads market data (QuantX Dataloader for ETF bars, Massive for
  Treasury yields and CPI, Yahoo Finance for long-history proxy indices). Caches live in `/tmp/haa_cache`.
* `exp/exp1.py` ... `exp6.py` experiments; `tests/` pytest; `results/` aggregate tables, `.png` plots, `RESULTS.md`.

## Commands
* Setup: `pip install -r requirements.txt`; keys `DATALOADER_API_KEY`, `MASSIVE_API_KEY` in an uncommitted `.env`.
* Tests: `python -m pytest -m "not market_data"`; with keys also `python -m pytest -m market_data`.
* Experiments (full paper configuration; there is no reduced mode): `python -m exp.exp1` ... `python -m exp.exp6`,
  or `bash reproduce.sh`.

## Conventions
* Parameters only in `src/config.py`; data only through `data/`; no `sys.path` edits.
* Never commit time series, caches or `.html` plots; `results/` holds aggregate tables and static images only.
* Experiment commands overwrite the files in `results/`; after a rerun, check the numbers and verdicts in
  `results/RESULTS.md` against the new files and update them by hand.
