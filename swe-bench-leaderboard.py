#!/usr/bin/env python3
import json
import argparse
from urllib.request import urlopen
from urllib.error import URLError

DEFAULT_URL = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"

def fetch_leaderboard(board: str, top: int | None = None, url: str | None = None):
    target_url = url or DEFAULT_URL
    try:
        with urlopen(target_url) as resp:
            data_bytes = resp.read()
            data = json.loads(data_bytes.decode("utf-8"))
    except URLError as e:
        raise RuntimeError(f"Failed to fetch leaderboard from {target_url}: {e}")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Invalid JSON from {target_url}: {e}")

    entries = None
    if isinstance(data, dict):
        if board in data:
            entries = data[board]
        else:
            for v in data.values():
                if isinstance(v, list):
                    entries = v
                    break
    elif isinstance(data, list):
        entries = data

    if entries is None:
        raise RuntimeError(f"Board '{board}' not found in leaderboard data.")

    if isinstance(entries, dict):
        for k in ("entries", "scores", "rows"):
            if isinstance(entries.get(k), list):
                entries = entries.get(k)
                break

    if not isinstance(entries, list):
        entries = [entries]

    if top is not None:
        entries = entries[:top]

    return entries

def format_entry(entry: dict) -> str:
    if not isinstance(entry, dict):
        return str(entry)
    name = entry.get("name") or entry.get("player") or entry.get("author") or entry.get("username")
    score = entry.get("score") or entry.get("points") or entry.get("value")
    parts = []
    if name:
        parts.append(str(name))
    if score is not None:
        parts.append(f"- {score}")
    return " ".join(parts)

def main():
    parser = argparse.ArgumentParser(description="Fetch SWE bench leaderboard from a JSON endpoint.")
    parser.add_argument("--board", required=True, help="Board name (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, default=None, help="Show top N entries (optional)")
    parser.add_argument("--url", default=None, help="Leaderboard JSON URL (optional)")
    args = parser.parse_args()

    try:
        entries = fetch_leaderboard(args.board, top=args.top, url=args.url)
    except Exception as e:
        print(f"Error: {e}")
        raise SystemExit(1)

    if not entries:
        print(f"No entries found for board '{args.board}'.")
        return

    for i, entry in enumerate(entries, start=1):
        print(f"{i:2d}. {format_entry(entry)}")

if __name__ == "__main__":
    main()
