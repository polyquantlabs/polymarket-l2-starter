# Polymarket & Kalshi Historical L2 Orderbook & Trade Starter Kit (Schema v2)

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/polyquantlabs/polymarket-l2-starter/blob/main/notebooks/polymarket_passive_maker_backtest.ipynb) [![PyPI](https://img.shields.io/pypi/v/polyquant-labs.svg)](https://pypi.org/project/polyquant-labs/)

Public prediction-market REST APIs return 1-minute midpoint history but do not retain
historical L2 orderbook deltas, resting L1/L2 queue sizes, or sequence/clock-hygiene
metadata needed to backtest passive limit-order execution and adverse selection.

Published by **[PolyQuant Labs](https://polyquantlabs.com)** (8.13B+ archived records across 3,480+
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
2. **`analyze_microstructure.py` & `notebooks/polymarket_passive_maker_backtest.ipynb`**:
   - Book, sequence contiguity & clock-hygiene invariants check
   - Deterministic L2 book reconstruction via `polyquant_labs.replay_l2_book()`
   - **Causal forward-only `ASOF` post-fill markout (`b.ts_ms >= fill_ts + horizon`)**
     grouped by `time_to_resolution_s` (final hour `<1h` vs. mid-life `>=1h`)
3. **Python SDK & Claude Code / Cursor MCP Server (`pip install polyquant-labs`)**:
   - CLI (`polyquant sync-parquet --sample-day`) & MCP Server (`polyquant-mcp`).

---

## Quickstart (Run Locally or in Google Colab in 10 Seconds)

```bash
pip install polyquant-labs duckdb
python3 analyze_microstructure.py
```

---

## Free 24-Hour Historical Sample Day & Full 8.13B+-Row Archive

- **Download a complete 24-hour historical day (`2026-12-23`) free:**
  Mint an instant `pq_sandbox_...` key at **[https://polyquantlabs.com/#sandbox](https://polyquantlabs.com/#sandbox)** or run:

```bash
polyquant sandbox-key --email you@domain.com
export POLYQUANT_API_KEY="pq_sandbox_..."
polyquant sync-parquet --sample-day --out-dir ./lake
```

- **Full 28+ Day Historical Backtest Pass (`$129` one-time) or Live API (`$199/mo`):**
  **[https://polyquantlabs.com/#pricing](https://polyquantlabs.com/#pricing)** • Guides: **[https://polyquantlabs.com/guides](https://polyquantlabs.com/guides)**
