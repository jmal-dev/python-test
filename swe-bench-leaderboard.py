#!/usr/bin/env python3
"""
SWE Bench Leaderboard Fetcher

A utility script to fetch and display the SWE bench leaderboard.
"""

import argparse
import json
import sys
from urllib.request import urlopen


def fetch_leaderboard():
    """Fetch the leaderboard data from the GitHub URL."""
    url = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"
    try:
        with urlopen(url) as response:
            data = json.loads(response.read().decode())
        return data
    except Exception as e:
        print(f"Error fetching leaderboard: {e}", file=sys.stderr)
        sys.exit(1)


def display_leaderboard(data, board_name, top=None):
    """Display the leaderboard for the specified board."""
    # Find the board by name
    board = None
    for b in data['leaderboards']:
        if b['name'] == board_name:
            board = b
            break
    
    if board is None:
        available_boards = [b['name'] for b in data['leaderboards']]
        print(f"Error: Board '{board_name}' not found. Available boards: {', '.join(available_boards)}", file=sys.stderr)
        sys.exit(1)
    
    entries = board.get('results', [])
    
    # Sort by resolved percentage (highest first)
    entries.sort(key=lambda x: x.get('resolved', 0), reverse=True)
    
    if top is not None:
        entries = entries[:top]
    
    print(f"SWE Bench Leaderboard - {board_name}")
    print("=" * 60)
    
    for i, entry in enumerate(entries, 1):
        name = entry.get('name', 'N/A')
        resolved = entry.get('resolved', 0)
        print(f"{i:2d}. {name}: {resolved:.1f}% resolved")
    
    if not entries:
        print("No entries found for this board.")


def main():
    parser = argparse.ArgumentParser(description="Fetch SWE Bench Leaderboard")
    parser.add_argument("--board", required=True,
                       help="Leaderboard type (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, 
                       help="Show top N entries (optional)")
    
    args = parser.parse_args()
    
    data = fetch_leaderboard()
    display_leaderboard(data, args.board, args.top)


if __name__ == "__main__":
    main()
