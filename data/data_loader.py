"""Market-data loading: ETF bars from the QuantX Dataloader, macro series from Massive,
long-history proxy indices from Yahoo Finance (only where Massive has no equivalent).

Every function returns monthly data indexed by ``pd.PeriodIndex(freq="M")``. Caches are
written outside the repository (``/tmp/haa_cache``).
"""

import hashlib
import io
import json
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf
from dotenv import load_dotenv

from src import config
from src import proxies

API_ROOT = "https://quantx-api.limex.pro/apis/dataloader"
MASSIVE_ROOT = "https://api.massive.com"
FIELDS = ("open", "high", "low", "close", "volume")
BATCH_SIZE = 15  # tickers per request; batches are split by ticker, never by date
MAX_PARALLEL = 4  # concurrent requests
RETRY_STATUSES = {429, 503, 504}
CACHE_DIR = Path(os.environ.get("HAA_CACHE_DIR", "/tmp/haa_cache"))


class DataloaderError(RuntimeError):
    """A failed Dataloader/Massive request or a load in which no ticker succeeded."""


def _keys() -> tuple[str, str]:
    load_dotenv()
    dataloader_key = os.environ.get("DATALOADER_API_KEY")
    massive_key = os.environ.get("MASSIVE_API_KEY")
    if not dataloader_key or not massive_key:
        raise DataloaderError("DATALOADER_API_KEY and MASSIVE_API_KEY must be set")
    return dataloader_key, massive_key


def _headers() -> dict[str, str]:
    dataloader_key, massive_key = _keys()
    return {
        "Authorization": f"Bearer {dataloader_key}",
        "X-Massive-Api-Key": massive_key,
    }


def _request(method: str, route: str, body: dict | None = None) -> dict:
    headers = _headers()
    if route != "/fetch-ohlcvs":
        del headers["X-Massive-Api-Key"]  # the Massive key goes to fetch-ohlcvs only
    for attempt in range(3):
        # Market data: QuantX Dataloader — https://quantx.limex.pro/
        #
        # Price history in this project is loaded through the QuantX Dataloader, a
        # research-ready market-data service available through a REST API and as an
        # MCP server for AI agents. It is built on market data from Massive
        # (https://massive.com/) and prepares every stock history for backtesting:
        #   - prices adjusted for dividends, ready for total-return research;
        #   - one continuous history when a company changes its ticker;
        #   - clean separation when a ticker has belonged to different companies;
        #   - careful corporate-action handling and fine-grained data polishing.
        #
        # Get your DATALOADER_API_KEY at https://quantx.limex.pro/ and your
        # MASSIVE_API_KEY at https://massive.com/.
        response = requests.request(
            method, API_ROOT + route, json=body, headers=headers, timeout=900
        )
        if response.status_code not in RETRY_STATUSES or attempt == 2:
            break
        time.sleep(float(response.headers.get("Retry-After") or 5 * 2**attempt))
    if response.status_code != 200:
        try:
            error = response.json()
        except ValueError:
            error = {"error": response.text[:200]}
        raise DataloaderError(
            f"{route}: HTTP {response.status_code} {error.get('code', '')}: "
            f"{error.get('error', '')} {error.get('details', '')}"
        )
    return response.json()


def _bars_of(answer: dict, request: dict, batch: int) -> pd.DataFrame:
    """The wide table of one answer: inline rows, or one CSV export when stored."""
    result = answer["result"]
    if not result.get("data_stored"):
        return pd.DataFrame(result["ohlcv_df"]["rows"])
    export = _request("POST", "/save-dataframe", {
        "result_id": result["result_id"],
        "ticker": f"batch{batch}",
        "dataset_name": "ohlcv",
        "timeframe": request["timeframe"],
        "start_date": request["start_date"],
        "end_date": request["end_date"],
        "file_format": "csv",
        "data_kind": "ohlcv",
    })
    link = _request("GET", f"/artifacts/{export['result']['artifact_id']}/download")
    csv = requests.get(link["result"]["url"], timeout=600)  # signed link, never logged
    csv.raise_for_status()
    return pd.read_csv(io.BytesIO(csv.content))


def _tidy(wide: pd.DataFrame, details: list[dict]) -> pd.DataFrame:
    """Wide columns to rows of timestamp, date, ticker, open..volume."""
    stamps = pd.to_datetime(wide["timestamp"], utc=True)
    frames = []
    for detail in details:
        if detail.get("error"):
            continue
        ticker, alias = detail["ticker"], detail.get("alias") or ""
        columns = {}
        for field in FIELDS:
            for name in (f"{ticker}_{field}", f"{alias}_{field}", field):
                if name in wide.columns:
                    columns[name] = field
                    break
            else:
                raise DataloaderError(f"{ticker}: no {field} column in the answer")
        bars = wide[list(columns)].rename(columns=columns)
        bars.insert(0, "ticker", ticker)
        bars.insert(0, "timestamp", stamps)
        frames.append(bars.dropna(subset=["close"]))
    bars = pd.concat(frames, ignore_index=True)
    local = bars["timestamp"].dt.tz_convert("America/New_York")
    bars.insert(1, "date", local.dt.normalize().dt.tz_localize(None))
    return bars.sort_values(["ticker", "timestamp"], ignore_index=True)


def _load_batch(request: dict, batch: int) -> tuple[pd.DataFrame, list[dict]]:
    answer = _request("POST", "/fetch-ohlcvs", request)
    details = answer["result"].get("ticker_details") or []
    loaded = [d for d in details if not d.get("error")]
    wide = _bars_of(answer, request, batch) if loaded else pd.DataFrame()
    return (_tidy(wide, details) if loaded else pd.DataFrame()), details


def load_ohlcv(
    tickers: list[str], start_date: str, end_date: str, timeframe: str = "1d",
    *, adjust_dividends: bool = True, yahoo_backstop: bool = True, use_cache: bool = True,
) -> tuple[pd.DataFrame, dict]:
    """Dividend-adjusted bars for ``tickers`` over the inclusive window, plus metadata.

    Returns rows of date, ticker, open..volume and a metadata dict holding every
    ticker's ``ticker_details`` entry, failed tickers, warnings and non-Massive sources.
    """
    request = {
        "timeframe": timeframe, "start_date": start_date, "end_date": end_date,
        "source": "massive", "adjust_dividends": adjust_dividends,
        "yahoo_backstop": yahoo_backstop,
    }
    tickers = list(dict.fromkeys(tickers))
    key = hashlib.sha256(
        json.dumps({**request, "tickers": sorted(tickers)}, sort_keys=True).encode()
    ).hexdigest()[:16]
    bars_path, meta_path = CACHE_DIR / f"bars_{key}.csv.gz", CACHE_DIR / f"bars_{key}.json"
    if use_cache and bars_path.exists() and meta_path.exists():
        bars = pd.read_csv(bars_path, parse_dates=["date"])
        return bars, json.loads(meta_path.read_text())

    batches = [tickers[i:i + BATCH_SIZE] for i in range(0, len(tickers), BATCH_SIZE)]
    with ThreadPoolExecutor(MAX_PARALLEL) as pool:
        results = list(pool.map(
            lambda item: _load_batch({**request, "tickers": item[1]}, item[0]),
            enumerate(batches),
        ))
    frames = [bars for bars, _ in results if not bars.empty]
    details = [d for _, batch_details in results for d in batch_details]
    failed = {d["ticker"]: d["error"] for d in details if d.get("error")}
    if not frames:
        raise DataloaderError(f"No ticker loaded: {failed}")
    bars = pd.concat(frames, ignore_index=True).drop(columns=["timestamp"])
    meta = {
        "request": request,
        "ticker_details": details,
        "failed": failed,
        "warnings": {d["ticker"]: d["warnings"] for d in details if d.get("warnings")},
        "non_massive_source": {
            d["ticker"]: d["data_source"] for d in details
            if d.get("data_source") not in (None, "massive")
        },
    }
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    bars.to_csv(bars_path, index=False)
    meta_path.write_text(json.dumps(meta, indent=2, default=str))
    return bars, meta


def _month_end_last(series: pd.Series) -> pd.Series:
    """Last observation of every calendar month, indexed by month period."""
    series = series.dropna()
    out = series.groupby(series.index.to_period("M")).last()
    out.index.name = None
    return out


def load_etf_monthly(tickers: list[str]) -> tuple[pd.DataFrame, dict]:
    """Month-end dividend-adjusted closes of ETFs (Dataloader daily bars, last bar of month)."""
    bars, meta = load_ohlcv(
        tickers, config.DATA_START_DATE, config.DATA_END_DATE, timeframe="1d"
    )
    wide = bars.pivot(index="date", columns="ticker", values="close").sort_index()
    wide = wide.loc[:, [t for t in tickers if t in wide.columns]]
    monthly = pd.DataFrame({t: _month_end_last(wide[t]) for t in wide.columns})
    return monthly, meta


def _massive_get(path: str, params: dict) -> list[dict]:
    """All pages of a Massive REST list endpoint (``next_url`` followed until absent)."""
    _, massive_key = _keys()
    headers = {"Authorization": f"Bearer {massive_key}"}
    url, rows, seen = MASSIVE_ROOT + path, [], set()
    while url and url not in seen:
        seen.add(url)
        response = requests.get(url, headers=headers, params=params, timeout=120)
        if response.status_code != 200:
            raise DataloaderError(f"Massive {path}: HTTP {response.status_code}")
        body = response.json()
        rows.extend(body.get("results", []))
        url, params = body.get("next_url"), None
    if not rows:
        raise DataloaderError(f"Massive {path}: empty result")
    return rows


def load_treasury_yields_monthly() -> pd.DataFrame:
    """Month-end US Treasury constant-maturity yields in percent (Massive economy data).

    Columns: yield_1_year, yield_5_year, yield_10_year (from 1962), yield_30_year
    (from 1977), yield_3_month (from 1981), yield_2_year (from 1976).
    """
    path = CACHE_DIR / "treasury_yields.csv"
    if path.exists():
        daily = pd.read_csv(path, index_col=0, parse_dates=True)
    else:
        rows = _massive_get("/fed/v1/treasury-yields", {
            "limit": 50000, "sort": "date.asc", "date.lte": config.DATA_END_DATE})
        daily = pd.DataFrame(rows).set_index("date")
        daily.index = pd.to_datetime(daily.index)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        daily.to_csv(path)
    return daily.groupby(daily.index.to_period("M")).last()


def load_cpi_monthly() -> pd.Series:
    """Monthly US CPI index level (Massive economy data)."""
    path = CACHE_DIR / "cpi.csv"
    if path.exists():
        cpi = pd.read_csv(path, index_col=0, parse_dates=True)["cpi"]
    else:
        rows = _massive_get("/fed/v1/inflation", {
            "limit": 50000, "sort": "date.asc", "fields": "date,cpi"})
        cpi = pd.DataFrame(rows).set_index("date")["cpi"]
        cpi.index = pd.to_datetime(cpi.index)
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cpi.to_csv(path)
    cpi.index = cpi.index.to_period("M")
    return cpi


def load_yahoo_monthly(symbols: list[str]) -> pd.DataFrame:
    """Month-end dividend-adjusted closes from Yahoo Finance (proxy indices and funds only)."""
    path = CACHE_DIR / f"yahoo_{hashlib.sha256(','.join(sorted(symbols)).encode()).hexdigest()[:12]}.csv"
    if path.exists():
        monthly = pd.read_csv(path, index_col=0)
        monthly.index = pd.PeriodIndex(monthly.index, freq="M")
        return monthly
    columns = {}
    for symbol in symbols:
        daily = yf.download(
            symbol, start="1959-12-01", end="2023-01-01", interval="1d",
            progress=False, auto_adjust=True,
        )
        if daily.empty:
            raise DataloaderError(f"Yahoo Finance returned no data for {symbol}")
        close = daily["Close"]
        close = close.iloc[:, 0] if isinstance(close, pd.DataFrame) else close
        columns[symbol] = _month_end_last(close)
    monthly = pd.DataFrame(columns)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    monthly.to_csv(path)
    return monthly


def load_total_return_panel(assets: list[str]) -> tuple[pd.DataFrame, dict]:
    """Monthly total-return index panel for ``assets`` with pre-inception history spliced in.

    Each ETF's live history (Dataloader) is extended backwards with proxy total-return
    series built in ``src.proxies`` from Massive yields/CPI and Yahoo Finance indices.
    Returns the index panel (base 100 at the first available month of each asset, months
    Dec 1969 - Dec 2022) and a metadata dict with per-asset first live month, first
    proxy month, proxy description and Dataloader ``ticker_details``.
    """
    etf, meta = load_etf_monthly(assets)
    yields = load_treasury_yields_monthly()
    cpi = load_cpi_monthly()
    yahoo = load_yahoo_monthly(proxies.YAHOO_SYMBOLS)
    # Massive carries dividend events only from 2007, so a Massive-sourced ETF history
    # is price-only before that; Yahoo Finance's dividend-adjusted series replaces it.
    massive_sourced = [d["ticker"] for d in meta["ticker_details"]
                       if d.get("data_source") == "massive" and not d.get("error")]
    yahoo_etf = load_yahoo_monthly(massive_sourced) if massive_sourced else pd.DataFrame()
    index = pd.period_range(config.PANEL_START, config.PANEL_END, freq="M")
    panel, info = {}, {}
    for asset in assets:
        source = yahoo_etf if asset in massive_sourced else etf
        live = source[asset].dropna() if asset in source.columns else pd.Series(dtype=float)
        proxy_ret, description = proxies.proxy_returns(asset, yields, cpi, yahoo)
        spliced = proxies.splice_with_proxy(live, proxy_ret)
        panel[asset] = spliced.reindex(index)
        first = spliced.first_valid_index()
        info[asset] = {
            "live_first": str(live.index.min()) if len(live) else None,
            "first_month": str(first) if first is not None else None,
            "proxy": description,
            "live_source": "yahoo" if asset in massive_sourced else "dataloader",
        }
    meta["assets"] = info
    return pd.DataFrame(panel, index=index), meta
