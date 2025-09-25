#!/usr/bin/env python3
"""
SWE Bench Leaderboard Fetcher

A utility script to fetch and display SWE bench leaderboards from GitHub.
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
            data = json.loads(response.read().decode())
        return data
    except Exception as e:
        print(f"Error fetching leaderboard data: {e}", file=sys.stderr)
        sys.exit(1)


def find_leaderboard(data, board_name):
    """Find a specific leaderboard by name."""
    for board in data['leaderboards']:
        if board['name'].lower() == board_name.lower():
            return board
    return None


def display_leaderboard(board_data, top_n=None):
    """Display the leaderboard data in a formatted way."""
    if not board_data:
        return False
    
    results = board_data.get('results', [])
    
    if top_n is not None:
        results = results[:top_n]
    
    print(f"SWE Bench Leaderboard - {board_data['name']}")
    print("=" * 60)
    
    for i, entry in enumerate(results, 1):
        name = entry.get('name', 'N/A')
        resolved = entry.get('resolved', 0)
        print(f"{i:2d}. {name}: {resolved:.1f}% resolved")
    
    print("=" * 60)
    return True


def list_available_boards(data):
    """List all available leaderboard names."""
    print("Available leaderboards:")
    for board in data['leaderboards']:
        print(f"  - {board['name']}")


def main():
    parser = argparse.ArgumentParser(description="Fetch SWE Bench leaderboard data")
    parser.add_argument("--board", required=True, 
                       help="Leaderboard to display (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, 
                       help="Show only top N entries")
    
    args = parser.parse_args()
    
    data = fetch_leaderboard_data()
    board_data = find_leaderboard(data, args.board)
    
    if not board_data:
        print(f"Error: Board '{args.board}' not found", file=sys.stderr)
        list_available_boards(data)
        sys.exit(1)
    
    display_leaderboard(board_data, args.top)


if __name__ == "__main__":
    main()
