# Polymarket & Kalshi Historical Orderbook & Trade Starter Kit (Apache Parquet + DuckDB)

Public prediction-market REST APIs return 1-minute midpoint history but do not retain
historical L2 orderbook updates, resting queue depth, or spread snapshots needed to
backtest passive fill rates and execution quality.

Event-level records preserve original exchange timestamps (`exchange_ts_ms`) so you can
replay orderbook state or aggregate to any interval in **Python, Rust, C++, TypeScript,
or DuckDB**.

Published by **[PolyQuant Labs](https://polyquantlabs.com)** (6.19B+ archived records), this starter
repository includes:

1. **Sample Zstd-Parquet Slices (`sample_data/*.parquet`)**:
   - `clob_snapshots_60s_sample.parquet` — Orderbook bid/ask depth, spread & midpoint
   - `clob_trades_sample.parquet` — Executed trades with `exchange_ts_ms` & `fee_rate`
   - `cex_ticks_sample.parquet` — Spot Binance & Coinbase bid/ask reference quotes
   - `oracle_twap_ticks_sample.parquet` — Historical settlement index reference values
2. **`analyze_microstructure.py`** — Reproducible DuckDB queries covering fee-regime
   costs, orderbook spread distributions, and `exchange_ts_ms` `ASOF JOIN` alignment.
3. **`sync_lake_client.py`** — Incremental Parquet mirror for the **6.19B+-row**
   archive (`clob_l2_deltas`, `clob_snapshots_60s`, `clob_trades`, `cex_ticks`,
   `cex_trades`, `oracle_twap_ticks`, `markets_catalog`).

---

## Quickstart (Run Locally in 10 Seconds)

```bash
pip install duckdb
python3 analyze_microstructure.py
```

---

## Free `0x` Wallet Markout X-Ray & Full 6.19B+-Row Raw Parquet Lake

- **Audit any Polymarket `0x` wallet for free (`3/day`, no wallet connect):**
  Measure post-fill price movement across multiple horizons, pickoff rate, and
  true Maker vs. Taker fee drag at **[https://polyquantlabs.com](https://polyquantlabs.com)**.
- **Mirror the full 6.19B+-row Raw Zstd-Parquet Data Lake:**

```bash
export POLYQUANT_INTERNAL_TOKEN="pq_quant_your_api_key"
python3 sync_lake_client.py --base-url https://polyquantlabs.com --mode sync-parquet --out-dir ./lake
```
