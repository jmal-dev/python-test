#!/usr/bin/env python3
import argparse
import json
import sys
try:
    from urllib.request import urlopen
except ImportError:
    from urllib2 import urlopen  # compatibility (Python 2) - not likely needed

LEADERBOARDS_URL = (
    "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"
)


def fetch_json(url: str):
    with urlopen(url) as resp:
        data = resp.read()
        if isinstance(data, bytes):
            data = data.decode("utf-8")
        return json.loads(data)


def extract_board_entries(data, board_name: str):
    # Try common structures
    if isinstance(data, dict):
        # 1. data["leaderboards"][board_name]
        lb = data.get("leaderboards")
        if isinstance(lb, dict) and board_name in lb:
            val = lb[board_name]
            if isinstance(val, list):
                return val
        # 2. data[board_name]
        if isinstance(data.get(board_name), list):
            return data[board_name]
        # 3. direct case-insensitive match across top-level lists
        for k, v in data.items():
            if isinstance(v, list) and isinstance(k, str) and k.lower() == board_name.lower():
                return v
        # 4. nested under data.get("leaderboard")
        lg = data.get("leaderboard")
        if isinstance(lg, dict) and isinstance(lg.get(board_name), list):
            return lg[board_name]
    raise ValueError("Board not found: {}".format(board_name))


def main():
    parser = argparse.ArgumentParser(description="Fetch SWE bench leaderboard data.")
    parser.add_argument("--board", dest="board", required=True, help="Board name (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", dest="top", type=int, default=None, help="Number of top entries to fetch (default: all)")
    parser.add_argument("--url", dest="url", default=LEADERBOARDS_URL, help="URL of leaderboard JSON (optional)")

    args = parser.parse_args()

    try:
        data = fetch_json(args.url)
    except Exception as e:
        print(f"Error fetching leaderboard: {e}", file=sys.stderr)
        sys.exit(2)

    try:
        entries = extract_board_entries(data, args.board)
    except Exception as e:
        print(f"Error parsing leaderboard: {e}", file=sys.stderr)
        sys.exit(2)

    if not isinstance(entries, list):
        print("Warning: board data is not a list; attempting to coerce.")
        if isinstance(entries, dict):
            # take first item if it's a dict
            entries = [entries]
        else:
            entries = []

    if args.top is not None:
        top_n = max(0, int(args.top))
        entries = entries[:top_n]

    # Print the top entries in JSON for easy consumption by tests
    print(json.dumps(entries, indent=2))


if __name__ == "__main__":
    main()
