#!/usr/bin/env python3
import argparse
import json
import sys
import urllib.request
import urllib.error

DEFAULT_URL = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"

def fetch_json(url):
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = resp.read().decode("utf-8")
            return json.loads(data)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"URL Error: {e.reason}")
    except Exception:
        raise

def extract_board(data, board_name):
    target = board_name.lower()
    if isinstance(data, dict):
        for key in ("leaderboards", "boards"):
            if key in data and isinstance(data[key], dict):
                inner = data[key]
                if board_name in inner:
                    return inner[board_name]
                for k, v in inner.items():
                    if isinstance(k, str) and k.lower() == target:
                        return v
        if board_name in data and isinstance(data[board_name], list):
            return data[board_name]
        for k, v in data.items():
            if isinstance(v, list) and isinstance(k, str) and k.lower() == target:
                return v
        def dfs(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    if isinstance(k, str) and k.lower() == target and isinstance(v, list):
                        return v
                    sub = dfs(v)
                    if sub is not None:
                        return sub
            elif isinstance(obj, list):
                for item in obj:
                    sub = dfs(item)
                    if sub is not None:
                        return sub
            return None
        res = dfs(data)
        if res is not None:
            return res
    if isinstance(data, list):
        filtered = [e for e in data if isinstance(e, dict) and str(e.get("board", "")).lower() == target]
        if filtered:
            return filtered
    return None

def normalize_entry(e):
    if isinstance(e, dict):
        name = e.get("name") or e.get("user") or e.get("author") or e.get("team") or e.get("participant") or ""
        score = e.get("score")
        t = e.get("time") or e.get("duration")
        return {"name": name, "score": score, "time": t, "raw": e}
    else:
        return {"name": str(e), "score": None, "time": None, "raw": e}

def format_entry(index, entry):
    name = entry.get("name", "")
    score = entry.get("score")
    if score is None:
        return f"{index+1}. {name}"
    return f"{index+1}. {name} - {score}"

def main():
    parser = argparse.ArgumentParser(description="Fetch SWE bench leaderboard and display a board.")
    parser.add_argument("--board", required=True, help="Board name to fetch (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, default=None, help="Show top N entries (optional)")
    parser.add_argument("--url", default=DEFAULT_URL, help="Leaderboard JSON URL (optional)")
    args = parser.parse_args()

    data = fetch_json(args.url)
    entries = extract_board(data, args.board)
    if entries is None:
        print(f"Board '{args.board}' not found in leaderboard data.", file=sys.stderr)
        sys.exit(2)

    normalized = [normalize_entry(e) for e in entries]

    numeric = [e for e in normalized if isinstance(e.get("score"), (int, float))]
    non_numeric = [e for e in normalized if e not in numeric]

    if numeric:
        numeric.sort(key=lambda x: (x.get("score") if isinstance(x.get("score"), (int, float)) else float("-inf")), reverse=True)
        normalized = numeric + non_numeric

    if args.top is not None and args.top > 0:
        normalized = normalized[: args.top]

    for idx, e in enumerate(normalized):
        print(format_entry(idx, e))

if __name__ == "__main__":
    main()
