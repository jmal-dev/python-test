#!/usr/bin/env python3
import sys
import json
import argparse
import urllib.request

LEADERBOARD_URL = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"

def fetch_json(url):
    with urllib.request.urlopen(url) as resp:
        body = resp.read()
    return json.loads(body.decode("utf-8"))

def extract_board(data, board_name):
    board_name_l = str(board_name).lower()

    # Case 1: dict with direct mapping: { "Verified": [ {..}, ... ] }
    if isinstance(data, dict):
        if board_name in data and isinstance(data[board_name], list):
            return data[board_name]

        # Case 2: nested lists under some keys
        for v in data.values():
            if isinstance(v, list) and all(isinstance(item, dict) for item in v):
                # try to detect entries for the requested board
                # if items have a 'board' field that matches
                for item in v:
                    if isinstance(item, dict) and str(item.get("board") or "").lower() == board_name_l:
                        return v
        # Case 3: data is a dict of boards -> list with 'board' field inside each item
        for v in data.values():
            if isinstance(v, list) and all(isinstance(it, dict) for it in v):
                filtered = [it for it in v if str(it.get("board") or "").lower() == board_name_l]
                if filtered:
                    return filtered

    # Case 4: data is a list of entries, possibly with a 'board' field
    if isinstance(data, list):
        filtered = [it for it in data if isinstance(it, dict) and str(it.get("board") or "").lower() == board_name_l]
        if filtered:
            return filtered
        return data  # fallback (unfiltered)

    return None

def format_entry(entry):
    if isinstance(entry, dict):
        name = entry.get("name") or entry.get("player") or entry.get("username") or entry.get("board") or str(entry)
        score = entry.get("score") or entry.get("points") or entry.get("value")
        return name if score is None else f"{name} - {score}"
    else:
        return str(entry)

def main():
    parser = argparse.ArgumentParser(description="Fetch and display SWE bench leaderboard for a specific board.")
    parser.add_argument("--board", required=True, help="Board name (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, default=None, help="Top N entries to display (default: all)")
    parser.add_argument("--url", default=LEADERBOARD_URL, help="URL to leaderboard JSON (default: SWE repository)")
    args = parser.parse_args()

    try:
        data = fetch_json(args.url)
    except Exception as e:
        print(f"Error fetching leaderboard: {e}", file=sys.stderr)
        sys.exit(1)

    entries = extract_board(data, args.board)
    if entries is None:
        print(f"Board '{args.board}' not found in leaderboard data.", file=sys.stderr)
        sys.exit(2)

    top = args.top if args.top is not None and args.top > 0 else len(entries)
    top = min(top, len(entries))
    for idx, ent in enumerate(entries[:top], start=1):
        if isinstance(ent, dict):
            name = ent.get("name") or ent.get("player") or ent.get("username") or ent.get("board") or ""
            score = ent.get("score") or ent.get("points") or ent.get("value")
        else:
            name = ""
            score = None
        line = f"{idx:2d}. {name}"
        if score is not None:
            line += f" - {score}"
        print(line)

if __name__ == "__main__":
    main()
