#!/usr/bin/env python3
"""Sync Zstd-Parquet partitions or fetch live bot regime feed from PolyQuant (for Vultr Bot)."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import urllib.request
from pathlib import Path


def _get_json(url: str, token: str) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "User-Agent": "PolyQuantSync/0.4",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="PolyQuant Bot Regime & Lake Sync Client")
    parser.add_argument(
        "--base-url", default=os.environ.get("POLYQUANT_URL", "http://127.0.0.1:8080")
    )
    parser.add_argument("--token", default=os.environ.get("POLYQUANT_INTERNAL_TOKEN", ""))
    parser.add_argument("--mode", choices=("regime", "sync-parquet"), default="regime")
    parser.add_argument("--table", default=None, help="Optional table filter for sync-parquet")
    parser.add_argument("--since-date", default=None, help="Optional YYYY-MM-DD filter")
    parser.add_argument("--out-dir", default="./polyquant_lake_mirror")
    args = parser.parse_args()

    if not args.token:
        raise SystemExit("Set --token or POLYQUANT_INTERNAL_TOKEN")

    base = args.base_url.rstrip("/")
    if args.mode == "regime":
        data = _get_json(f"{base}/api/v1/bot/regime-feed", args.token)
        print(json.dumps(data, indent=2))
        return

    params: list[str] = []
    if args.table:
        params.append(f"table={args.table}")
    if args.since_date:
        params.append(f"since_date={args.since_date}")
    qs = ("?" + "&".join(params)) if params else ""
    manifest = _get_json(f"{base}/api/v1/lake/manifest{qs}", args.token)

    out_root = Path(args.out_dir)
    downloaded = 0
    skipped = 0
    for item in manifest.get("files", []):
        dest = out_root / item["table"] / item["date_part"] / item["filename"]
        if dest.exists() and dest.stat().st_size == item["bytes"]:
            skipped += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(
            f"{base}{item['download_path']}",
            headers={
                "Authorization": f"Bearer {args.token}",
                "User-Agent": "PolyQuantSync/0.4",
            },
        )
        tmp = dest.with_suffix(".parquet.tmp")
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = resp.read()
        expected_sha = item.get("sha256")
        if expected_sha and hashlib.sha256(payload).hexdigest() != expected_sha:
            raise RuntimeError(f"SHA-256 mismatch on {item['download_path']}")
        tmp.write_bytes(payload)
        tmp.replace(dest)
        downloaded += 1

    print(
        json.dumps(
            {
                "downloaded_files": downloaded,
                "skipped_existing": skipped,
                "out_dir": str(out_root),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
