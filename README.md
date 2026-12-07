# Hybrid Asset Allocation (HAA)

Paper: *Dual and Canary Momentum with Rising Yields/Inflation: Hybrid Asset Allocation (HAA)*,
Wouter J. Keller and Jan Willem Keuning, March 2023 (v0.98). The paper gives no link to code or data.

The repository replicates the paper's monthly ETF allocation strategies: 13612U momentum (L=1), relative momentum
(TopX = NO/2), absolute momentum (bad assets replaced by the best cash asset BIL/IEF), and the single TIP canary.

| Script | Content | Paper |
|---|---|---|
| `exp.exp1` | Top4 of 12 vs Top4 of 8 assets, dual momentum only | Figs 1-2 |
| `exp.exp2` | TIP 13612U momentum and bad-month count | Fig 5 |
| `exp.exp3` | HAA-Balanced, 60/40 benchmark, cash-fraction decomposition | Figs 6-7, 16 |
| `exp.exp4` | BAA-Balanced comparison | Figs 8, 17 |
| `exp.exp5` | HAA-16, HAA-12, HAA-4 robustness | Figs 9-11 |
| `exp.exp6` | HAA-Simple and the canary / absolute-momentum ablations | Figs 12-15 |

## Layout

* `src/` library modules (`config.py` holds all parameters; momentum, strategies, backtest, metrics, proxies, reporting).
* `exp/` experiment scripts; `data/data_loader.py` loads all market data; `tests/` pytest suite.
* `results/` aggregate tables and static plots; `results/RESULTS.md` compares replicated and paper values.

## Usage

```bash
pip install -r requirements.txt
cp .env.example .env                  # fill in DATALOADER_API_KEY and MASSIVE_API_KEY
python -m pytest -m "not market_data"
python -m pytest -m market_data       # needs the keys
python -m exp.exp1                    # ... through exp6
bash reproduce.sh                     # tests and all experiments
```

All experiments run the paper's full configuration (Dec 1970 - Dec 2022, all assets); downloaded data are cached
under `/tmp/haa_cache`. Deviations from the paper (data sources, pre-inception proxies, undefined conventions) are
listed in `results/RESULTS.md`.
