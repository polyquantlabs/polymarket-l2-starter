#!/usr/bin/env python3
"""Reproducible Polymarket & Kalshi Orderbook, Fee-Schedule & ASOF JOIN Analysis (DuckDB)."""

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

print("\n=== 2. Orderbook Spread & Depth Distribution Across Active Markets ===")
for row in con.execute("""
    SELECT venue,
           COUNT(*) AS snapshots,
           ROUND(AVG(spread) * 100.0, 2) AS mean_spread_cents,
           ROUND(QUANTILE_CONT(spread, 0.5) * 100.0, 2) AS median_spread_cents
    FROM read_parquet('sample_data/clob_snapshots_60s_sample.parquet')
    WHERE spread > 0 AND spread < 0.50
    GROUP BY 1
    ORDER BY snapshots DESC
""").fetchall():
    print(
        f"  {row[0]:<18} snapshots={row[1]:<5} "
        f"mean_spread={row[2]}c   median_spread={row[3]}c"
    )

print("\n=== 3. Exchange-Timestamp ASOF JOIN: CLOB Trades vs. Spot Reference Quotes ===")
for row in con.execute("""
    SELECT t.symbol,
           COUNT(*) AS clob_fills,
           ROUND(AVG(t.price), 4) AS avg_clob_px,
           ROUND(AVG(0.5 * (c.bid + c.ask)), 2) AS avg_spot_mid_usd
    FROM read_parquet('sample_data/clob_trades_sample.parquet') t
    ASOF JOIN read_parquet('sample_data/cex_ticks_sample.parquet') c
      ON t.symbol = c.symbol AND t.exchange_ts_ms >= c.exchange_ts_ms
    WHERE t.symbol IN ('BTC', 'ETH', 'SOL', 'XRP')
    GROUP BY 1
    ORDER BY clob_fills DESC
""").fetchall():
    print(f"  {row[0]:<6} fills={row[1]:<5} avg_clob_px={row[2]:<8} spot_mid=${row[3]}")
