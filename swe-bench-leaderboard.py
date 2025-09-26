#!/usr/bin/env python3
"""
SWE Bench Leaderboard Fetcher

A utility script to fetch and display the SWE bench leaderboard data.
"""

import argparse
import json
import sys
from urllib.request import urlopen


def fetch_leaderboard_data():
    """Fetch leaderboard data from the GitHub URL."""
    url = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"
    try:
        with urlopen(url) as response:
            return json.load(response)
    except Exception as e:
        print(f"Error fetching leaderboard data: {e}", file=sys.stderr)
        sys.exit(1)


def find_leaderboard(data, board_name):
    """Find a specific leaderboard by name."""
    for board in data['leaderboards']:
        if board['name'] == board_name:
            return board
    return None


def display_leaderboard(board_data, top_n=None):
    """Display the leaderboard entries sorted by resolved score."""
    if not board_data:
        print(f"Error: Board not found.", file=sys.stderr)
        sys.exit(1)
    
    entries = board_data.get('results', [])
    
    # Sort by resolved score (descending)
    entries.sort(key=lambda x: x.get('resolved', 0), reverse=True)
    
    if top_n is not None:
        entries = entries[:top_n]
    
    print(f"\n{board_data['name']} Leaderboard:")
    print("-" * 60)
    
    for i, entry in enumerate(entries, 1):
        name = entry.get('name', 'N/A')
        resolved = entry.get('resolved', 'N/A')
        print(f"{i:2d}. {name}: {resolved}%")


def main():
    parser = argparse.ArgumentParser(description="Fetch SWE bench leaderboard data")
    parser.add_argument("--board", required=True, 
                       help="Which leaderboard to display (Verified, Lite, Multimodal, etc.)")
    parser.add_argument("--top", type=int, 
                       help="Show top N entries (default: show all)")
    
    args = parser.parse_args()
    
    data = fetch_leaderboard_data()
    board_data = find_leaderboard(data, args.board)
    
    if not board_data:
        available_boards = [board['name'] for board in data['leaderboards']]
        print(f"Error: Board '{args.board}' not found. Available boards: {', '.join(available_boards)}", file=sys.stderr)
        sys.exit(1)
    
    display_leaderboard(board_data, args.top)


if __name__ == "__main__":
    main()
