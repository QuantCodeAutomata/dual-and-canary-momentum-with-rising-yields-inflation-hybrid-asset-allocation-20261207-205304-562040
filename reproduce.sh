#!/usr/bin/env bash
set -e
python -m pytest -m "not market_data"
for i in 1 2 3 4 5 6; do python -m exp.exp$i; done
