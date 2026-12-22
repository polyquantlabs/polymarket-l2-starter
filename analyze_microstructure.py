#!/usr/bin/env python3
"""Reproducible Raw-Tick Polymarket Orderbook, Fee-Drag & Chainlink TWAP-60 Analysis (DuckDB)."""

import duckdb

con = duckdb.connect(":memory:")

print("=== 1. Quadratic Taker Fee Drag by Market Regime ===")
for row in con.execute("""
    SELECT CASE
               WHEN fee_rate >= 0.04 THEN 'BTC Short-Window (0.05 Maker Shield)'
               WHEN fee_rate > 0.0 THEN 'Crypto (0.01 Quadratic Fee)'
               ELSE 'Event Contract (0.00 Zero Fee)'
           END AS fee_regime,
           COUNT(*) AS trades,
           ROUND(SUM(price * size), 2) AS volume_usd,
           ROUND(SUM(size * fee_rate * price * (1.0 - price)), 2) AS est_taker_fees_usd
    FROM read_parquet('sample_data/clob_trades_sample.parquet')
    GROUP BY 1
    ORDER BY volume_usd DESC
""").fetchall():
    print(f"  {row[0]:<36} trades={row[1]:<5} vol=${row[2]:<10,.2f} est_fees=${row[3]:,.2f}")

print("\n=== 2. Nanosecond ASOF JOIN: Aligning CLOB Fills to Raw Binance/Coinbase Spot Ticks ===")
for row in con.execute("""
    SELECT t.symbol,
           COUNT(*) AS clob_fills,
           ROUND(AVG(ABS(t.received_utc_ns - c.received_utc_ns) / 1e6), 2) AS avg_sync_delta_ms,
           ROUND(AVG(c.ask - c.bid), 4) AS avg_spot_cex_spread_usd
    FROM read_parquet('sample_data/clob_trades_sample.parquet') t
    ASOF JOIN read_parquet('sample_data/cex_ticks_sample.parquet') c
      ON t.symbol = c.symbol AND t.received_utc_ns >= c.received_utc_ns
    WHERE t.symbol IN ('BTC', 'ETH', 'SOL', 'XRP')
    GROUP BY 1
    ORDER BY clob_fills DESC
""").fetchall():
    print(
        f"  {row[0]:<6} fills={row[1]:<5} "
        f"mean_tick_age={row[2]} ms   spot_spread=${row[3]}"
    )

print("\n=== 3. Chainlink 60s TWAP Settlement Feed vs. Spot CEX Basis (bps) ===")
for row in con.execute("""
    SELECT symbol,
           COUNT(*) AS ticks,
           ROUND(AVG(ABS(cex_basis_bps)), 2) AS mean_abs_basis_bps,
           ROUND(MAX(ABS(cex_basis_bps)), 2) AS max_abs_basis_bps
    FROM read_parquet('sample_data/oracle_twap_ticks_sample.parquet')
    WHERE twap_60s > 0
    GROUP BY 1
    ORDER BY 1
""").fetchall():
    print(f"  {row[0]:<6} ticks={row[1]:<5} mean_basis={row[2]} bps   max_basis={row[3]} bps")
