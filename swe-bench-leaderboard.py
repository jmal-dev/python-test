#!/usr/bin/env python3
import argparse
import json
import sys
import urllib.request

def fetch(url: str):
    with urllib.request.urlopen(url) as resp:
        data = resp.read()
    return json.loads(data.decode("utf-8"))

def extract_board(data, board_name: str):
    norm = board_name.lower()

    # First-pass: direct keys matching the board name
    def walk_direct(obj):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if isinstance(v, list) and k.lower() == norm:
                    return v
            if "boards" in obj and isinstance(obj["boards"], dict):
                for k, v in obj["boards"].items():
                    if isinstance(v, list) and k.lower() == norm:
                        return v
            for v in obj.values():
                r = walk_direct(v)
                if isinstance(r, list):
                    return r
        elif isinstance(obj, list):
            for item in obj:
                r = walk_direct(item)
                if isinstance(r, list):
                    return r
        return None

    res = walk_direct(data)
    if isinstance(res, list):
        return res

    # Second-pass: look for lists where items have a board field matching the target
    def walk_by_board(obj):
        if isinstance(obj, list):
            if obj and all(isinstance(it, dict) for it in obj):
                if any(str(it.get("board","")).lower() == norm for it in obj):
                    return obj
            for it in obj:
                r = walk_by_board(it)
                if isinstance(r, list):
                    return r
        elif isinstance(obj, dict):
            for v in obj.values():
                r = walk_by_board(v)
                if isinstance(r, list):
                    return r
        return None

    res2 = walk_by_board(data)
    if isinstance(res2, list):
        return res2

    # As a last resort, return any list of dicts that contains a name or score
    def walk_any_list(obj):
        if isinstance(obj, list):
            if obj and all(isinstance(it, dict) for it in obj):
                return obj
            for it in obj:
                r = walk_any_list(it)
                if isinstance(r, list):
                    return r
        elif isinstance(obj, dict):
            for v in obj.values():
                r = walk_any_list(v)
                if isinstance(r, list):
                    return r
        return None

    res3 = walk_any_list(data)
    if isinstance(res3, list):
        return res3

    return []

def score_of(entry):
    if isinstance(entry, dict):
        for k in ("score","points","value","rating","result"):
            if k in entry:
                val = entry[k]
                if isinstance(val, (int, float)):
                    return val
                try:
                    return float(val)
                except Exception:
                    return 0
    return 0

def pretty_board(entries):
    lines = []
    for idx, e in enumerate(entries, 1):
        if isinstance(e, dict):
            name = e.get("name") or e.get("player") or e.get("id") or f"entry_{idx}"
            s = score_of(e)
            if s:
                lines.append(f"{idx}. {name} - {s}")
            else:
                lines.append(f"{idx}. {name}")
        else:
            lines.append(f"{idx}. {e}")
    return lines

def main():
    parser = argparse.ArgumentParser(description="Fetch and display SWE bench leaderboard")
    parser.add_argument("--board", required=True, help="Board name (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, default=None, help="Show only top N entries (optional)")
    parser.add_argument("--url", default="https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json", help="Leaderboard JSON URL")
    args = parser.parse_args()

    try:
        data = fetch(args.url)
    except Exception as exc:
        print(f"Error fetching leaderboard: {exc}", file=sys.stderr)
        sys.exit(2)

    entries = extract_board(data, args.board)
    if not isinstance(entries, list) or len(entries) == 0:
        print(f"No leaderboard entries found for board {args.board}", file=sys.stderr)
        sys.exit(0)

    entries_sorted = sorted(entries, key=score_of, reverse=True)
    if args.top is not None and args.top > 0:
        entries_sorted = entries_sorted[: args.top]

    header = f"Leaderboard: {args.board}"
    print(header)
    for line in pretty_board(entries_sorted):
        print(line)

if __name__ == "__main__":
    main()
