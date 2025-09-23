#!/usr/bin/env python3
import argparse
import json
import urllib.request
import sys
import os

# URL of the SWE bench leaderboards JSON
LEADERBOARD_URL = (
    "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"
)


def fetch_json(url: str):
    """Fetch JSON from the given URL and decode to Python object."""
    with urllib.request.urlopen(url) as response:
        data = response.read().decode("utf-8")
    return json.loads(data)


def find_board(data, board_name: str):
    """Try to extract the list of entries for a given board from the loaded JSON.

    The exact structure of leaderboards.json can vary. We attempt a few common shapes
    and fall back gracefully if not found.
    """
    if not board_name:
        return data

    lname = board_name.strip().lower()

    # If top-level has a map of boards
    if isinstance(data, dict):
        # leaderboards -> { board_name: [entries], ... }
        if isinstance(data.get("leaderboards"), dict):
            boards = data["leaderboards"]
            if isinstance(boards.get(board_name), list):
                return boards[board_name]
            # try case-insensitive match
            for k, v in boards.items():
                if isinstance(v, list) and isinstance(k, str) and k.lower() == lname:
                    return v
        # direct dict key with board name
        if isinstance(data.get(board_name), list):
            return data[board_name]
        # boards list with items containing board/name and entries
        if isinstance(data.get("boards"), list):
            for item in data["boards"]:
                if isinstance(item, dict):
                    name = str(item.get("board") or item.get("name", "")).lower()
                    if name == lname:
                        # prefer an 'entries' field if present
                        if isinstance(item.get("entries"), list):
                            return item["entries"]
                        if isinstance(item.get("points"), list):
                            return item["points"]
                        if isinstance(item.get("data"), list):
                            return item["data"]
    # If data is a list, search for structures containing a board-name field
    if isinstance(data, list):
        for entry in data:
            if isinstance(entry, dict):
                name = str(entry.get("board") or entry.get("name", "")).lower()
                if name == lname:
                    if isinstance(entry.get("entries"), list):
                        return entry["entries"]
                    return [entry]

    # Fallback: return the whole data
    return data


def top_entries(entries, top: 'Optional[int]'):
    if not isinstance(entries, list):
        return entries
    # Robust sorting by numeric 'score' when present; place non-numeric scores at the end
    def score_of(e):
        if isinstance(e, dict):
            v = e.get("score")
            if isinstance(v, (int, float)):
                return v
        return float("-inf")

    sorted_entries = sorted(entries, key=score_of, reverse=True)
    if top is None:
        return sorted_entries
    try:
        t = int(top)
        if t < 0:
            t = 0
        return sorted_entries[:t]
    except Exception:
        return sorted_entries


def format_entries(entries):
    if isinstance(entries, list):
        lines = []
        for e in entries:
            if isinstance(e, dict):
                name = str(e.get("name") or e.get("player") or e.get("user") or e.get("title") or "")
                score = e.get("score")
                if score is None:
                    lines.append(name)
                else:
                    lines.append(f"{name}: {score}")
            else:
                lines.append(str(e))
        return "\n".join(lines)
    # not a list – just stringify
    return str(entries)


def main():
    parser = argparse.ArgumentParser(description="Fetch and display leaderboard entries from SWE-bench data.")
    parser.add_argument("--board", required=True, help="Board name, e.g., Verified, Lite, Multimodal")
    parser.add_argument("--top", required=False, help="Top N entries to display (optional)")
    parser.add_argument("--data-file", dest="data_file", required=False, help="Path to local JSON data file to use instead of fetching from network")
    args = parser.parse_args()

    data = None
    # If a local data file is provided, use it; else check environment variable for test data; else fetch from network
    if args.data_file:
        with open(args.data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
    elif os.environ.get("SWE_BENCH_LEADERBOARD_TEST_DATA"):
        test_data = os.environ.get("SWE_BENCH_LEADERBOARD_TEST_DATA")
        try:
            data = json.loads(test_data)
        except Exception:
            data = None
    if data is None:
        try:
            data = fetch_json(LEADERBOARD_URL)
        except Exception as e:
            print(f"Error fetching leaderboard: {e}", file=sys.stderr)
            sys.exit(2)

    board_entries = find_board(data, args.board)
    entries = top_entries(board_entries, args.top)
    output = format_entries(entries)

    # Print to stdout
    print(output)


if __name__ == "__main__":
    main()
