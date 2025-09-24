#!/usr/bin/env python3
import argparse
import json
import sys
from urllib import request

DEFAULT_URL = (
    "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"
)

def fetch(url: str):
    with request.urlopen(url, timeout=10) as resp:
        data = resp.read()
    return json.loads(data.decode("utf-8"))

def extract_entries(data, board: str):
    if isinstance(data, dict):
        if board in data and isinstance(data[board], list):
            return data[board]
        if "boards" in data and isinstance(data["boards"], dict):
            b = data["boards"].get(board)
            if isinstance(b, list):
                return b
        for k, v in data.items():
            if isinstance(v, list) and str(k).lower() == board.lower():
                return v
        for v in data.values():
            if isinstance(v, list):
                filtered = [e for e in v if isinstance(e, dict) and str(e.get("board") or "").lower() == board.lower()]
                if filtered:
                    return filtered
    if isinstance(data, list):
        filtered = []
        for e in data:
            if isinstance(e, dict) and str(e.get("board") or "").lower() == board.lower():
                filtered.append(e)
        if filtered:
            return filtered
        return data
    return []

def normalize_entry(e):
    if not isinstance(e, dict):
        return {"name": str(e), "score": None, "raw": e}
    name = e.get("name") or e.get("player") or e.get("user") or e.get("team") or e.get("board") or "unknown"
    score = None
    for key in ("score","points","value","total"):
        if key in e:
            score = e[key]
            break
    if score is None:
        for v in e.values():
            if isinstance(v, (int, float)):
                score = v
                break
    return {"name": name, "score": score, "raw": e}

def main():
    parser = argparse.ArgumentParser(description="Fetch SWE bench leaderboard.")
    parser.add_argument("--board", required=True, help="Board name (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, default=None, help="Number of top entries to display (optional)")
    parser.add_argument("--url", default=DEFAULT_URL, help="URL to fetch leaderboard JSON (optional)")
    args = parser.parse_args()

    try:
        data = fetch(args.url)
    except Exception as exc:
        print(f"Error fetching leaderboard: {exc}", file=sys.stderr)
        sys.exit(2)

    items = extract_entries(data, args.board)
    if not isinstance(items, list):
        items = [items]

    normalized = [normalize_entry(e) for e in items if isinstance(e, dict)]
    if not normalized and items:
        normalized = [{"name": str(it), "score": None, "raw": it} for it in items]

    normalized.sort(key=lambda x: (-(x.get("score") or 0)))
    if args.top is not None:
        normalized = normalized[: max(0, args.top)]
    if not normalized:
        print(f"No entries found for board {args.board}.")
        sys.exit(0)
    print(f"Leaderboard: {args.board}")
    print(f"{'Rank':<6}{'Name':<40}{'Score'}")
    for i, entry in enumerate(normalized, start=1):
        name = str(entry.get("name") or "unknown")
        score = entry.get("score")
        score_str = str(score) if score is not None else ""
        print(f"{i:<6}{name:<40}{score_str}")

if __name__ == "__main__":
    main()
