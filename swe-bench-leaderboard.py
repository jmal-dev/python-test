#!/usr/bin/env python3
import json
import urllib.request
import argparse
import sys

LEADERBOARD_URL = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"

def fetch_json(url):
    with urllib.request.urlopen(url) as resp:
        data = resp.read()
    return json.loads(data.decode())

def parse_entries(entries, top=None):
    if not isinstance(entries, list):
        return []
    def get_score(e):
        try:
            return float(e.get('score', 0))
        except Exception:
            return 0.0
    sorted_entries = sorted(entries, key=get_score, reverse=True)
    if top is not None:
        sorted_entries = sorted_entries[:top]
    return sorted_entries

def format_entry(e, idx=None):
    name = e.get('name') or e.get('user') or e.get('team') or str(e)
    score = e.get('score')
    if idx is not None:
        return f"{idx}. {name} - {score}"
    else:
        return f"{name} - {score}"

def main():
    parser = argparse.ArgumentParser(description="Fetch SWE bench leaderboard data.")
    parser.add_argument('--board', type=str, help="Board name (e.g., Verified, Lite, Multimodal)")
    parser.add_argument('--top', type=int, help="Top N entries to display (e.g., 10)")
    parser.add_argument('--url', type=str, default=LEADERBOARD_URL, help="Leaderboard JSON URL")
    args = parser.parse_args()

    try:
        data = fetch_json(args.url)
    except Exception as exc:
        print(f"Error fetching leaderboard: {exc}", file=sys.stderr)
        return 1

    # No specific board requested: print all boards
    if isinstance(data, dict) and not args.board:
        for board_name, entries in data.items():
            print(f"Board: {board_name}")
            if isinstance(entries, list):
                items = parse_entries(entries, args.top)
                for i, e in enumerate(items, start=1):
                    print(format_entry(e, i))
            else:
                print(entries)
        return 0

    # Specific board requested
    if isinstance(data, dict) and args.board:
        entries = data.get(args.board)
        if entries is None:
            print(f"Board '{args.board}' not found in leaderboard data.", file=sys.stderr)
            return 2
        if isinstance(entries, list):
            items = parse_entries(entries, args.top)
            for i, e in enumerate(items, start=1):
                print(format_entry(e, i))
            return 0
        else:
            print(entries)
            return 0

    # If data is a list
    if isinstance(data, list):
        items = parse_entries(data, args.top)
        for i, e in enumerate(items, start=1):
            print(format_entry(e, i))
        return 0

    print("Unsupported data format.", file=sys.stderr)
    return 3

if __name__ == '__main__':
    raise SystemExit(main())
