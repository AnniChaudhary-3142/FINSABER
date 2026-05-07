"""Download Nifty sectoral price data via yfinance and persist it in the
formats FINSABER expects.

Outputs:
  - data/india/all_nifty_prices.csv          (SP500-style schema; pooled)
  - data/india/<sector>_2010_2024.pkl        (FinMemDataset format, per sector)

The CSV is consumed by ``backtest.toolkit.operation_utils.load_price_dataset``
when the env var ``FINSABER_PRICE_CSV`` points at it. The pickles back the
``data_loader`` field of the trade config used by the sector setups.

Usage:
    python scripts/download_nifty_data.py \
        --date_from 2010-01-01 --date_to 2024-01-01
"""
from __future__ import annotations

import argparse
import os
import pickle
import time
from collections import defaultdict
from pathlib import Path

import pandas as pd
import requests
import yfinance as yf

from backtest.data_util.nifty_sectors import NIFTY_SECTORS

# Browser-like headers so Yahoo Finance doesn't block the requests.
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


def _make_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(_HEADERS)
    return s


def _flatten_batch(raw: pd.DataFrame, tickers: list[str]) -> pd.DataFrame:
    """Flatten a yfinance batch download (multi-level columns) into long format."""
    if raw is None or raw.empty:
        return pd.DataFrame()

    frames = []
    for ticker in tickers:
        try:
            if isinstance(raw.columns, pd.MultiIndex):
                df = raw.xs(ticker, axis=1, level=1).copy()
            else:
                df = raw.copy()
        except KeyError:
            continue

        df = df.rename(columns={
            "Open": "open", "High": "high", "Low": "low",
            "Close": "close", "Adj Close": "adjusted_close", "Volume": "volume",
        })
        df = df.reset_index().rename(columns={"Date": "date", "Datetime": "date"})
        df["symbol"] = ticker
        keep = ["date", "symbol", "open", "high", "low", "close", "adjusted_close", "volume"]
        df = df[[c for c in keep if c in df.columns]].dropna(subset=["close"])
        if not df.empty:
            frames.append(df)

    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def download_sector(tickers: list[str], date_from: str, date_to: str) -> pd.DataFrame:
    """Download all tickers for a sector in a single batch call."""
    session = _make_session()
    ticker_str = " ".join(tickers)
    try:
        raw = yf.download(
            ticker_str,
            start=date_from,
            end=date_to,
            group_by="ticker",
            auto_adjust=False,
            progress=False,
            session=session,
            threads=False,   # serial to avoid triggering rate limits
        )
    except Exception as e:
        print(f"  [warn] batch download failed: {e}")
        return pd.DataFrame()

    df = _flatten_batch(raw, tickers)

    # Log which tickers had no data
    if not df.empty:
        found = set(df["symbol"].unique())
        for t in tickers:
            if t not in found:
                print(f"  [warn] no data for {t}")
    return df


def build_finmem_pickle(df: pd.DataFrame) -> dict:
    """Convert long-format price df into {date: {"price": {ticker: {...}}}}."""
    out: dict = defaultdict(lambda: {"price": {}})
    for row in df.itertuples(index=False):
        d = row.date
        if isinstance(d, pd.Timestamp):
            d = d.date()
        elif isinstance(d, str):
            d = pd.to_datetime(d).date()
        out[d]["price"][row.symbol] = {
            "open": float(row.open),
            "high": float(row.high),
            "low": float(row.low),
            "close": float(row.close),
            "adjusted_close": float(row.adjusted_close),
            "volume": int(row.volume) if not pd.isna(row.volume) else 0,
        }
    return dict(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date_from", default="2010-01-01")
    parser.add_argument("--date_to", default="2024-01-01")
    parser.add_argument("--out_dir", default=os.path.join("data", "india"))
    parser.add_argument("--sectors", default=None,
                        help="Comma-separated subset of sector keys (default: all)")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    sectors = NIFTY_SECTORS
    if args.sectors:
        wanted = {s.strip() for s in args.sectors.split(",")}
        sectors = {k: v for k, v in NIFTY_SECTORS.items() if k in wanted}
        if not sectors:
            raise SystemExit(f"No matching sectors in {list(NIFTY_SECTORS)}")

    pooled_frames = []
    for sector, tickers in sectors.items():
        print(f"Downloading {sector} ({len(tickers)} tickers)…")
        df = download_sector(tickers, args.date_from, args.date_to)
        if df.empty:
            print(f"  [skip] {sector}: no data retrieved")
            continue

        pooled_frames.append(df)

        pkl_path = out_dir / f"{sector}_{args.date_from[:4]}_{args.date_to[:4]}.pkl"
        with open(pkl_path, "wb") as f:
            pickle.dump(build_finmem_pickle(df), f)
        print(f"  → {pkl_path}  ({df['symbol'].nunique()} tickers, {len(df)} rows)")

        # Small pause between sectors to avoid hammering Yahoo Finance
        time.sleep(2)

    if not pooled_frames:
        raise SystemExit("Nothing downloaded. Check your internet connection or try again later.")

    pooled = pd.concat(pooled_frames, ignore_index=True).drop_duplicates(["date", "symbol"])
    pooled["date"] = pd.to_datetime(pooled["date"]).dt.strftime("%Y-%m-%d")
    csv_path = out_dir / "all_nifty_prices.csv"
    pooled.to_csv(csv_path, index=False)
    print(f"\nPooled CSV → {csv_path}  ({pooled['symbol'].nunique()} tickers, {len(pooled)} rows)")
    print(f"Set FINSABER_PRICE_CSV={csv_path} before running backtests.")


if __name__ == "__main__":
    main()
