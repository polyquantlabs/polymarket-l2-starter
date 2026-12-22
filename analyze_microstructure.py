#!/usr/bin/env python3
"""Reproducible Polymarket Historical Orderbook, Fee-Drag & Chainlink TWAP-60 Analysis (DuckDB)."""

import duckdb

con = duckdb.connect(":memory:")

print("=== 1. Quadratic Taker Fee Drag by Market Regime ===")
for row in con.execute("""
    SELECT CASE
               WHEN fee_rate >= 0.04 THEN 'BTC 5m/15m (0.05 Maker Shield)'
               WHEN fee_rate > 0.0 THEN 'Crypto 0.01 + 150ms Speed-Bump'
               ELSE 'Event Contract (0.00 Zero Fee)'
           END AS fee_regime,
           COUNT(*) AS trades,
           ROUND(SUM(price * size), 2) AS volume_usd,
           ROUND(SUM(size * fee_rate * price * (1.0 - price)), 2) AS est_taker_fees_usd
    FROM read_parquet('sample_data/clob_trades_sample.parquet')
    GROUP BY 1
    ORDER BY volume_usd DESC
""").fetchall():
    print(f"  {row[0]:<34} trades={row[1]:<5} vol=${row[2]:<10,.2f} est_fees=${row[3]:,.2f}")

print("\n=== 2. Binance/Coinbase 250ms Order-Flow Imbalance vs. Polymarket Buy Share ===")
for row in con.execute("""
    SELECT CASE
               WHEN cex_ofi_250ms > 1000 THEN 'Positive CEX OFI (>+$1k/250ms)'
               WHEN cex_ofi_250ms < -1000 THEN 'Negative CEX OFI (<-$1k/250ms)'
               ELSE 'Neutral CEX OFI'
           END AS binance_coinbase_lead,
           COUNT(*) AS clob_trades,
           ROUND(
               100.0 * SUM(CASE WHEN side = 'BUY' THEN size ELSE 0 END) / NULLIF(SUM(size), 0),
               1
           ) AS clob_buy_pct
    FROM read_parquet('sample_data/clob_trades_sample.parquet')
    WHERE symbol IN ('BTC', 'ETH', 'SOL', 'XRP') AND cex_mid > 0
    GROUP BY 1
""").fetchall():
    print(f"  {row[0]:<34} trades={row[1]:<5} buy_share={row[2]}%")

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
