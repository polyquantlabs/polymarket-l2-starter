#!/usr/bin/env python3
"""Reproducible Polymarket & Kalshi Schema v2 Invariants, Queue, Fee & Forward-ASOF Suite."""

import duckdb

con = duckdb.connect(":memory:")

print("=== 1. Book, Sequence & Clock Hygiene Invariants Check ===")
inv_snap = con.execute("""
    SELECT COUNT(*) AS snapshots,
           SUM(
               CASE WHEN best_bid >= best_ask AND best_bid > 0 AND best_ask < 1 THEN 1 ELSE 0 END
           ) AS crossed_books,
           SUM(CASE WHEN best_bid_size < 0 OR best_ask_size < 0 THEN 1 ELSE 0 END) AS negative_sizes
    FROM read_parquet('sample_data/clob_snapshots_60s_sample.parquet')
""").fetchone()
inv_delta = con.execute("""
    SELECT COUNT(*) AS l2_deltas,
           SUM(CASE WHEN size < 0 THEN 1 ELSE 0 END) AS neg_delta_sizes,
           SUM(CASE WHEN seq != prev_seq + 1 THEN 1 ELSE 0 END) AS non_contiguous_seq,
           SUM(CASE WHEN seq_gap THEN 1 ELSE 0 END) AS ws_resync_gaps,
           SUM(CASE WHEN ts_reset THEN 1 ELSE 0 END) AS clock_resets,
           ROUND(QUANTILE_CONT(feed_lag_ms, 0.5), 1) AS median_feed_lag_ms
    FROM read_parquet('sample_data/clob_l2_deltas_sample.parquet')
""").fetchone()
print(
    f"  Snapshots: {inv_snap[0]} checked | crossed_books={inv_snap[1]} | "
    f"negative_sizes={inv_snap[2]}"
)
print(
    f"  L2 Deltas: {inv_delta[0]} checked | non_contiguous_seq={inv_delta[2]} | "
    f"ws_gaps={inv_delta[3]} | ts_resets={inv_delta[4]} | median_feed_lag={inv_delta[5]}ms"
)

print("\n=== 2. Resolved Fill Fees & Sweep vs. Top-of-Book Hit Profile ===")
for row in con.execute("""
    SELECT fee_rate_bps,
           COUNT(*) AS fills,
           ROUND(SUM(price * size), 2) AS notional_usd,
           ROUND(SUM(taker_fee_usd), 2) AS resolved_taker_fees_usd,
           SUM(
               CASE
                   WHEN side = 'BUY' AND best_ask_size > 0 AND size > best_ask_size THEN 1
                   WHEN side = 'SELL' AND best_bid_size > 0 AND size > best_bid_size THEN 1
                   ELSE 0
               END
           ) AS multi_level_sweeps
    FROM read_parquet('sample_data/clob_trades_sample.parquet')
    GROUP BY 1
    ORDER BY notional_usd DESC
""").fetchall():
    print(
        f"  fee_bps={row[0]:<4} fills={row[1]:<5} vol=${row[2]:<10,.2f} "
        f"taker_fees=${row[3]:<7,.2f} sweeps={row[4]}"
    )

print("\n=== 3. Causal Forward-Only ASOF Markout (+60s) by Time-to-Resolution ===")
# Strictly forward ASOF JOIN: matches the first book event AT OR AFTER (fill_ts + 60,000ms)
# so post-fill markouts never look backward or leak pre-horizon quotes.
con.execute("""
    CREATE TEMP VIEW book_timeline AS
    SELECT asset_id,
           CAST(received_utc_ns // 1000000 AS BIGINT) AS ts_ms,
           mid AS ref_px
    FROM read_parquet('sample_data/clob_snapshots_60s_sample.parquet')
    WHERE mid > 0.0 AND mid < 1.0
    UNION ALL
    SELECT asset_id,
           exchange_ts_ms AS ts_ms,
           price AS ref_px
    FROM read_parquet('sample_data/clob_trades_sample.parquet')
    WHERE price > 0.0 AND price < 1.0
""")
for row in con.execute("""
    WITH targets AS (
        SELECT asset_id,
               side,
               price AS fill_px,
               size,
               time_to_resolution_s,
               exchange_ts_ms + 60000 AS target_60s_ms,
               CASE
                   WHEN time_to_resolution_s IS NULL THEN 'open_or_unscheduled'
                   WHEN time_to_resolution_s < 3600 THEN 'final_hour (<1h to resolution)'
                   ELSE 'mid_life (>=1h to resolution)'
               END AS lifecycle_bucket
        FROM read_parquet('sample_data/clob_trades_sample.parquet')
    )
    SELECT t.lifecycle_bucket,
           COUNT(*) AS total_fills,
           COUNT(b.ref_px) AS matched_forward_60s,
           ROUND(
               AVG(
                   CASE WHEN t.side = 'BUY' THEN 1.0 ELSE -1.0 END
                   * (b.ref_px - t.fill_px) * 100.0
               ),
               3
           ) AS mean_forward_60s_markout_cents
    FROM targets t
    ASOF LEFT JOIN book_timeline b
      ON t.asset_id = b.asset_id AND b.ts_ms >= t.target_60s_ms
    GROUP BY 1
    ORDER BY total_fills DESC
""").fetchall():
    print(
        f"  {row[0]:<32} fills={row[1]:<5} forward_matched={row[2]:<5} "
        f"mean_+60s_markout={row[3]}c"
    )

print("\n=== 4. Orderbook Spread & Tick-Precision Distribution Across Venues ===")
for row in con.execute("""
    SELECT s.venue,
           COUNT(*) AS snapshots,
           ROUND(AVG(s.spread) * 100.0, 2) AS mean_spread_cents,
           ROUND(QUANTILE_CONT(s.spread, 0.5) * 100.0, 2) AS median_spread_cents,
           ROUND(QUANTILE_CONT(s.best_bid_size + s.best_ask_size, 0.5), 1) AS median_l1_shares
    FROM read_parquet('sample_data/clob_snapshots_60s_sample.parquet') s
    WHERE s.spread > 0 AND s.spread < 0.50
    GROUP BY 1
    ORDER BY snapshots DESC
""").fetchall():
    print(
        f"  {row[0]:<18} snapshots={row[1]:<5} mean_spread={row[2]}c "
        f"median_spread={row[3]}c median_L1_depth={row[4]} sh"
    )
