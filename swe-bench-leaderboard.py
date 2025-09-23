#!/usr/bin/env python3
import sys
import json
import urllib.request

LEADERBOARD_URL = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"

def fetch_leaderboard(url=LEADERBOARD_URL):
    try:
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = resp.read()
            return json.loads(data.decode('utf-8'))
    except Exception:
        return {}

def extract_board(data, board=None, top=10):
    items = []
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict):
        for v in data.values():
            if isinstance(v, list):
                items.extend(v)
            elif isinstance(v, dict):
                for vv in v.values():
                    if isinstance(vv, list):
                        items.extend(vv)

    board_items = []
    for it in items:
        if not isinstance(it, dict):
            continue
        if board:
            name = str(it.get('board') or it.get('name') or it.get('title') or '')
            if name.lower() != board.lower():
                continue
        board_items.append(it)

    def score_key(x):
        for k in ('score','points','total','value','resolved'):
            v = x.get(k)
            if isinstance(v, (int, float)):
                return v
        return 0

    board_items.sort(key=score_key, reverse=True)

    try:
        top_n = int(top)
    except Exception:
        top_n = 10
    return board_items[:top_n]

def format_output(items):
    lines = []
    for it in items:
        if not isinstance(it, dict):
            lines.append(str(it))
            continue
        b = it.get('board') or it.get('name') or it.get('title') or ''
        s = it.get('score') or it.get('points') or it.get('value') or it.get('resolved') or ''
        author = it.get('author') or it.get('user') or ''
        if b and s != '':
            if author:
                lines.append(f"{b}: {s} - {author}")
            else:
                lines.append(f"{b}: {s}")
        elif s != '':
            name = it.get('name') or it.get('title') or it.get('board') or ''
            if author:
                lines.append(f"{name}: {s} - {author}")
            else:
                lines.append(f"{name}: {s}")
        else:
            lines.append(str(it))
    return "\n".join(lines)

def main(argv=None):
    import argparse
    if argv is None:
        argv = sys.argv[1:]
    parser = argparse.ArgumentParser(prog="swe-bench-leaderboard.py")
    parser.add_argument('--board', dest='board', help='Board name to filter', default=None)
    parser.add_argument('--top', dest='top', help='Top N results', default='10')
    args = parser.parse_args(argv)

    data = fetch_leaderboard()
    items = extract_board(data, board=args.board, top=args.top)
    out = format_output(items)
    if out:
        print(out)
    else:
        print("No data")

if __name__ == '__main__':
    main()
