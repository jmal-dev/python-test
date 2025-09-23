#!/usr/bin/env python3
"""
Python utility script to fetch and display SWE bench leaderboard data.

Usage:
  python swe-bench-leaderboard.py --board Verified --top 10
  python swe-bench-leaderboard.py --board Lite
  python swe-bench-leaderboard.py --board Multimodal

This script fetches the leaderboard JSON from:
https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json

It will attempt to discover the specified board in a flexible manner and print
entries in a readable format. If a top value is provided, only that many entries
will be shown.
"""

import argparse
import json
import sys
from typing import Any, Dict, List, Optional
try:
    # Python 3 standard library for HTTP requests without extra deps
    from urllib.request import urlopen
except Exception:
    urlopen = None  # type: ignore

LEADERBOARDS_URL = (
    "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"
)


def fetch_json(url: str) -> Any:
    if urlopen is None:
        raise RuntimeError("URL opening not available in this Python env")
    with urlopen(url, timeout=20) as resp:
        if resp.status != 200:
            raise RuntimeError(f"HTTP error while fetching leaderboard: {resp.status}")
        data = resp.read().decode("utf-8")
        return json.loads(data)


def extract_entries_for_board(data: Any, board_name: str) -> List[Dict[str, Any]]:
    # Try a few heuristic ways to locate board entries
    board_key = board_name
    # 1) Direct match on top-level keys (case-insensitive)
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(k, str) and k.lower() == board_key.lower():
                entries = _normalize_entries(v)
                if entries:
                    return entries
    # 2) Board in a nested dict under keys like boards, leaderboard, etc.
    if isinstance(data, dict):
        for v in data.values():
            if isinstance(v, dict):
                # Some structures: { "Verified": { "entries": [...] } }
                if isinstance(v.get(board_key), (list, dict)):
                    entries = _normalize_entries(v[board_key])
                    if entries:
                        return entries
                # find any dict that has a key named like board
                if board_key.lower() in (str(k).lower() for k in v.keys()):
                    entries = _normalize_entries(v.get(board_key))
                    if entries:
                        return entries
    # 3) Fallback: search for any list that contains dicts with name/score keys
    def _scan(obj: Any) -> List[Dict[str, Any]]:
        if isinstance(obj, list):
            # Keep only dict items that look like leaderboard rows
            rows = []
            for item in obj:
                if isinstance(item, dict) and ("name" in item or "score" in item):
                    rows.append(item)
            return rows
        if isinstance(obj, dict):
            for v in obj.values():
                rows = _scan(v)
                if rows:
                    return rows
        return []
    entries = _scan(data)
    if entries:
        return entries
    return []


def _normalize_entries(entries_source: Any) -> List[Dict[str, Any]]:
    # Normalize various possible shapes into a list of dicts with at least name/score fields
    if isinstance(entries_source, list):
        normalized = []
        for e in entries_source:
            if isinstance(e, dict):
                # If it already has name/score, keep as is
                normalized.append(e)
            else:
                # Not a dict; skip
                continue
        return normalized
    if isinstance(entries_source, dict):
        # If it is a dict with an "entries" key, unwrap it
        if "entries" in entries_source and isinstance(entries_source["entries"], list):
            return _normalize_entries(entries_source["entries"])
        # If it is a single entry-like dict, return as single-item list
        if "name" in entries_source or "score" in entries_source:
            return [entries_source]
        # Otherwise, try to collect any list inside
        for v in entries_source.values():
            if isinstance(v, list):
                return _normalize_entries(v)
    return []


def format_entry(entry: Dict[str, Any], idx: int) -> str:
    name = entry.get("name") or entry.get("player") or entry.get("user") or entry.get("team", "Unknown")
    score = entry.get("score")
    # Score could be nested or named differently
    if score is None:
        for key in ("points", "value", "score_value", "value1"):
            if key in entry:
                score = entry.get(key)
                break
    return f"{idx + 1}. {name} - {score if score is not None else ''}"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch and display SWE bench leaderboard data")
    parser.add_argument("--board", required=True, help="Board name (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, default=None, help="Show only the top N entries (optional)")
    args = parser.parse_args(argv)

    try:
        data = fetch_json(LEADERBOARDS_URL)
    except Exception as exc:
        print(f"Error: {exc}")
        return 2

    entries = extract_entries_for_board(data, args.board)
    if not entries:
        print(f"Board not found or has no entries: {args.board}")
        return 1

    if args.top is not None:
        entries = entries[: max(0, args.top)]

    # Print entries
    for idx, entry in enumerate(entries):
        print(format_entry(entry, idx))
    return 0


if __name__ == "__main__":
    sys.exit(main())
