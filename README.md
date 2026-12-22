# Polymarket & Kalshi Historical L2 Orderbook & Trade Starter Kit (Schema v2)

Public prediction-market REST APIs return 1-minute midpoint history but do not retain
historical L2 orderbook deltas, resting L1/L2 queue sizes, or sequence/clock-hygiene
metadata needed to backtest passive limit-order execution and adverse selection.

Published by **[PolyQuant Labs](https://polyquantlabs.com)** (6.58B+ archived records across 460+
Polymarket & Kalshi US markets), this MIT-licensed starter kit includes **Schema v2**
event-level & snapshot Parquet slices for **Python, Rust, C++, TypeScript, or DuckDB**:

1. **Sample Zstd-Parquet Slices (`sample_data/*.parquet`)**:
   - `clob_l2_deltas_sample.parquet` — Event-level L2 price-level deltas with per-asset
     monotonic `seq`, `prev_seq`, `seq_gap` (WebSocket reconnect/resync flag),
     `exchange_ts_ms`, `receive_ts_ms`, `feed_lag_ms`, and `ts_reset`.
   - `clob_trades_sample.parquet` — Executed fills stamped at ingest with `market_id`,
     `resolution_ts_ms`, **`time_to_resolution_s`**, contemporaneous top-of-book
     `best_bid`/`best_ask`/`best_bid_size`/`best_ask_size` (to distinguish sweeps from
     L1 hits), and fill-time `fee_rate_bps` + `taker_fee_usd`.
   - `clob_snapshots_60s_sample.parquet` — Multi-level `bids_json`/`asks_json`, L1 sizes,
     and spread snapshots across Polymarket & Kalshi US.
   - `markets_catalog_sample.parquet` — Contract metadata including `tick_size`,
     `price_decimals` (`0.01` vs `0.001` vs `0.0001`), `min_order_size`, `neg_risk`,
     EIP-712 `verifying_contract`, and `resolution_ts_ms`.
   - `cex_ticks_sample.parquet`, `cex_trades_sample.parquet`,
     and `oracle_twap_ticks_sample.parquet`.
   *(Note: Polymarket's public CLOB WebSocket broadcasts aggregated L2 size per price
   level rather than L3 individual order counts per level.)*
2. **`analyze_microstructure.py`** — Reproducible DuckDB queries:
   - Book, sequence contiguity & clock-hygiene invariants check
   - Fill-time fee drag & multi-level sweep vs. L1 hit breakdown
   - **Causal forward-only `ASOF` post-fill markout (`b.ts_ms >= fill_ts + horizon`)**
     grouped by `time_to_resolution_s` (final hour `<1h` vs. mid-life `>=1h`)
3. **`sync_lake_client.py`** — Incremental Parquet mirror for the **6.58B+-row**
   archive with SHA-256 verification and HTTP Byte-Range (`206 Partial Content`) support.

---

## Quickstart (Run Locally in 10 Seconds)

```bash
pip install duckdb
python3 analyze_microstructure.py
```

---

## Free `0x` Wallet Markout X-Ray & Full 6.58B+-Row Parquet Archive

- **Audit any Polymarket `0x` wallet for free (`3/day`, no wallet connect):**
  Causal forward-only post-fill markouts across sub-second to settlement horizons,
  final-hour vs. mid-life breakdown, and Maker vs. Taker fees at **[https://polyquantlabs.com](https://polyquantlabs.com)**.
- **Mirror the full 6.58B+-row Zstd-Parquet Archive:**

```bash
export POLYQUANT_INTERNAL_TOKEN="pq_quant_your_api_key"
python3 sync_lake_client.py --base-url https://polyquantlabs.com --mode sync-parquet --out-dir ./lake
```
