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
import datetime
import os
import pickle
from collections import defaultdict
from pathlib import Path

import pandas as pd
import yfinance as yf

from backtest.data_util.nifty_sectors import NIFTY_SECTORS


def _flatten_yf_download(df: pd.DataFrame, ticker: str) -> pd.DataFrame:
    """Flatten a yfinance single-ticker download into the SP500 long format."""
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.copy()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.rename(columns={
        "Open": "open", "High": "high", "Low": "low",
        "Close": "close", "Adj Close": "adjusted_close", "Volume": "volume",
    })
    df = df.reset_index().rename(columns={"Date": "date"})
    df["symbol"] = ticker
    keep = ["date", "symbol", "open", "high", "low", "close", "adjusted_close", "volume"]
    return df[[c for c in keep if c in df.columns]].dropna(subset=["close"])


def download_sector(tickers: list[str], date_from: str, date_to: str) -> pd.DataFrame:
    frames = []
    for t in tickers:
        try:
            raw = yf.download(t, start=date_from, end=date_to, progress=False, auto_adjust=False)
        except Exception as e:
            print(f"  [warn] {t}: {e}")
            continue
        flat = _flatten_yf_download(raw, t)
        if flat.empty:
            print(f"  [warn] no data for {t}")
        else:
            frames.append(flat)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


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
            print(f"  [skip] {sector}: no data")
            continue

        pooled_frames.append(df)

        pkl_path = out_dir / f"{sector}_{args.date_from[:4]}_{args.date_to[:4]}.pkl"
        with open(pkl_path, "wb") as f:
            pickle.dump(build_finmem_pickle(df), f)
        print(f"  → {pkl_path}  ({df['symbol'].nunique()} tickers, {len(df)} rows)")

    if not pooled_frames:
        raise SystemExit("Nothing downloaded.")

    pooled = pd.concat(pooled_frames, ignore_index=True).drop_duplicates(["date", "symbol"])
    pooled["date"] = pd.to_datetime(pooled["date"]).dt.strftime("%Y-%m-%d")
    csv_path = out_dir / "all_nifty_prices.csv"
    pooled.to_csv(csv_path, index=False)
    print(f"\nPooled CSV → {csv_path}  ({pooled['symbol'].nunique()} tickers, {len(pooled)} rows)")
    print(f"Set FINSABER_PRICE_CSV={csv_path} before running backtests.")


if __name__ == "__main__":
    main()
