# Polymarket Historical L2 Orderbook, Trades & TWAP-60 Starter Kit (Parquet + DuckDB)

Polymarket's public CLOB REST API (`clob.polymarket.com`) **does not store historical
L2 orderbook deltas**, top-of-book queue depth, or time-aligned Binance/Coinbase
microprices and Chainlink 60-second settlement TWAP ticks needed to backtest
market-making and arbitrage bots accurately.

Built by **[PolyQuant Labs](https://polyquantlabs.com)** (6.15B+ recorded rows), this starter kit
includes:

1. **Real Zstd-Parquet Sample Slices (`sample_data/*.parquet`)**:
   - `clob_trades_sample.parquet` — CLOB fills stamped with quadratic `fee_rate`,
     synchronized `cex_mid`, and `250ms` CEX order-flow imbalance (`cex_ofi_250ms`)
   - `clob_snapshots_60s_sample.parquet` — Best bid/ask, spread, queue depth, and
     midpoint snapshots across Polymarket event & crypto contracts
   - `cex_ticks_sample.parquet` — Sub-second Binance + Coinbase microprices & OFI
   - `oracle_twap_ticks_sample.parquet` — Polymarket Chainlink `TWAP-60` settlement
     oracle ticks vs. spot CEX basis (`cex_basis_bps`)
2. **`analyze_microstructure.py`** — Zero-copy DuckDB script measuring quadratic
   taker fee drag, CEX `250ms` lead-lag, and Chainlink TWAP-60 settlement lag.
3. **`sync_lake_client.py`** — 1-command client to stream the **6.15B+-row**
   multi-month Zstd-Parquet data lake (`clob_l2_deltas`, `clob_snapshots_60s`,
   `clob_trades`, `cex_ticks`, `oracle_twap_ticks`, `markets_catalog`) or query
   partitions remotely via DuckDB `httpfs` HTTP `Range` (`206 Partial Content`).

---

## Quickstart (Run Locally in 10 Seconds)

```bash
pip install duckdb
python3 analyze_microstructure.py
```

---

## Free `0x` Wallet Markout X-Ray & Full 6.15B+-Row Parquet Data Lake

- **Audit any Polymarket `0x` wallet for free (`3/day`, no wallet connect):**
  Check `+250ms / +1s / +60s / +5m` post-fill markout decay, sniper pickoff rate,
  and true Maker vs. Taker fee drag at **[https://polyquantlabs.com](https://polyquantlabs.com)**.
- **Mirror the full 6.15B+-row Zstd-Parquet Data Lake:**

```bash
export POLYQUANT_INTERNAL_TOKEN="pq_quant_your_api_key"
python3 sync_lake_client.py --base-url https://polyquantlabs.com --mode sync-parquet --out-dir ./lake
```
