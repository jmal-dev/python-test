#!/usr/bin/env python3
import sys
import json
import argparse
import urllib.request
import ssl
import urllib.parse

def fetch_json(url: str):
    try:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme == 'file':
            with urllib.request.urlopen(url, timeout=15) as resp:
                data = resp.read()
        else:
            ctx = ssl.create_default_context()
            with urllib.request.urlopen(url, timeout=15, context=ctx) as resp:
                data = resp.read()
        return json.loads(data.decode('utf-8'))
    except Exception as e:
        print(f"Error fetching leaderboard: {e}", file=sys.stderr)
        sys.exit(1)

def extract_entries(board_name: str, data):
    board_key = board_name.strip()
    if isinstance(data, dict):
        if board_key in data:
            return data[board_key]
        for k, v in data.items():
            if isinstance(k, str) and k.lower() == board_key.lower():
                return v
        for v in data.values():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                return v
    elif isinstance(data, list):
        return data
    return None

def normalize_entry_name(item):
    if isinstance(item, dict):
        return str(item.get('name') or item.get('participant') or item.get('user') or item.get('board') or item)
    return str(item)

def extract_score(item):
    if isinstance(item, dict):
        for k in ['score','points','value','rating']:
            if k in item:
                val = item[k]
                try:
                    return float(val)
                except:
                    return None
    return None

def print_entries(entries, top=None):
    if not isinstance(entries, list):
        print("No leaderboard entries found.", file=sys.stderr)
        return
    def score_key(it):
        s = extract_score(it)
        return s if s is not None else 0.0
    sorted_entries = sorted(entries, key=score_key, reverse=True)
    if top is not None:
        sorted_entries = sorted_entries[:top]
    for idx, item in enumerate(sorted_entries, start=1):
        if isinstance(item, dict):
            name = normalize_entry_name(item)
            score = extract_score(item)
            if score is not None:
                print(f"{idx}. {name} - {score}")
            else:
                print(f"{idx}. {name}")
        else:
            print(f"{idx}. {item}")

def main():
    parser = argparse.ArgumentParser(description="Fetch SWE bench leaderboard.")
    parser.add_argument('--board', required=True, help='Board name, e.g., Verified, Lite, Multimodal')
    parser.add_argument('--top', type=int, default=None, help='Top N entries to display')
    parser.add_argument('--url', default='https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json',
                        help='Leaderboard JSON URL')
    args = parser.parse_args()

    data = fetch_json(args.url)
    entries = extract_entries(args.board, data)
    if entries is None:
        print(f"Board '{args.board}' not found in leaderboard data.", file=sys.stderr)
        sys.exit(1)

    print_entries(entries, top=args.top)

if __name__ == '__main__':
    main()
