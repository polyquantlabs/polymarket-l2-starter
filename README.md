# Polymarket & Kalshi Raw Historical Orderbook, Trades & TWAP-60 Starter Kit (Parquet)

Neither Polymarket (`clob.polymarket.com`) nor Kalshi retains downloadable sub-second
historical L2 orderbook deltas, resting queue depth, or nanosecond-stamped spot
Binance/Coinbase quotes & Chainlink 60-second settlement TWAP ticks needed to backtest
market-making and systematic trading bots accurately.

**Zero arbitrary resampled windows:** Every event is recorded raw with exact nanosecond
arrival (`received_utc_ns`) and exchange (`exchange_ts_ms`) timestamps so you can build
your own custom horizons, volume clocks, or `ASOF JOIN` signals in **Rust, C++, Python,
TypeScript, or DuckDB**.

Built by **[PolyQuant Labs](https://polyquantlabs.com)** (6.18B+ recorded rows), this starter kit
includes:

1. **Real Raw Zstd-Parquet Sample Slices (`sample_data/*.parquet`)**:
   - `clob_trades_sample.parquet` — Raw CLOB fills with nanosecond `received_utc_ns`
     and dynamic quadratic `fee_rate`
   - `clob_snapshots_60s_sample.parquet` — Orderbook depth, spread & midpoint snapshots
   - `cex_ticks_sample.parquet` (& `cex_trades` in full lake) — Raw Binance + Coinbase
     top-of-book quotes & un-resampled trade executions
   - `oracle_twap_ticks_sample.parquet` — Polymarket Chainlink `TWAP-60` settlement
     oracle ticks vs. spot CEX basis (`cex_basis_bps`)
2. **`analyze_microstructure.py`** — Zero-copy DuckDB script demonstrating quadratic
   fee drag, nanosecond `ASOF JOIN` tick alignment, and Chainlink TWAP-60 settlement lag.
3. **`sync_lake_client.py`** — 1-command client to mirror the **6.18B+-row**
   multi-month Zstd-Parquet lake (`clob_l2_deltas`, `clob_snapshots_60s`, `clob_trades`,
   `cex_ticks`, `cex_trades`, `oracle_twap_ticks`, `markets_catalog`) or query via
   DuckDB `httpfs` HTTP `Range` (`206 Partial Content`).

---

## Quickstart (Run Locally in 10 Seconds)

```bash
pip install duckdb
python3 analyze_microstructure.py
```

---

## Free `0x` Wallet Markout X-Ray & Full 6.18B+-Row Raw Parquet Lake

- **Audit any Polymarket `0x` wallet for free (`3/day`, no wallet connect):**
  Measure post-fill price movement across multiple horizons, pickoff rate, and
  true Maker vs. Taker fee drag at **[https://polyquantlabs.com](https://polyquantlabs.com)**.
- **Mirror the full 6.18B+-row Raw Zstd-Parquet Data Lake:**

```bash
export POLYQUANT_INTERNAL_TOKEN="pq_quant_your_api_key"
python3 sync_lake_client.py --base-url https://polyquantlabs.com --mode sync-parquet --out-dir ./lake
```
