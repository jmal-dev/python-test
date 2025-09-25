#!/usr/bin/env python3
"""
SWE Bench Leaderboard Utility

A Python script to fetch and display the SWE bench leaderboard from:
https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json

Usage:
    python swe-bench-leaderboard.py --board Verified --top 10
    python swe-bench-leaderboard.py --board Lite
    python swe-bench-leaderboard.py --board Multimodal
"""

import argparse
import json
import sys
from urllib.request import urlopen
from urllib.error import URLError, HTTPError

LEADERBOARD_URL = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"

def fetch_leaderboard():
    """Fetch the leaderboard data from the GitHub URL."""
    try:
        with urlopen(LEADERBOARD_URL) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except HTTPError as e:
        print(f"HTTP Error {e.code}: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except URLError as e:
        print(f"URL Error: {e.reason}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"JSON Decode Error: {e}", file=sys.stderr)
        sys.exit(1)

def display_leaderboard(data, board_name, top_n=None):
    """Display the leaderboard for a specific board."""
    # Find the board by name
    board = None
    available_boards = []
    
    for b in data['leaderboards']:
        available_boards.append(b['name'])
        if b['name'].lower() == board_name.lower():
            board = b
            break
    
    if board is None:
        print(f"Error: Board '{board_name}' not found. Available boards: {', '.join(available_boards)}", file=sys.stderr)
        sys.exit(1)
    
    entries = board.get('results', [])
    
    if top_n is not None:
        entries = entries[:top_n]
    
    print(f"\n{board['name']} Leaderboard")
    print("=" * 60)
    
    if not entries:
        print("No entries found for this board.")
        return
    
    for i, entry in enumerate(entries, 1):
        name = entry.get('name', 'N/A')
        resolved = entry.get('resolved', 'N/A')
        print(f"{i:2d}. {name:<40} {resolved}%")

def main():
    parser = argparse.ArgumentParser(description="SWE Bench Leaderboard Utility")
    parser.add_argument('--board', required=True, 
                       help='Board name (e.g., Verified, Lite, Multimodal)')
    parser.add_argument('--top', type=int, 
                       help='Number of top entries to display')
    
    args = parser.parse_args()
    
    data = fetch_leaderboard()
    display_leaderboard(data, args.board, args.top)

if __name__ == "__main__":
    main()
