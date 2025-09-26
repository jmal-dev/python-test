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
    """Fetch leaderboard data from the GitHub repository."""
    url = "https://raw.githubusercontent.com/SWE-bench/swe-bench.github.io/master/data/leaderboards.json"
    try:
        with urlopen(url) as response:
            data = json.loads(response.read().decode())
        return data
    except Exception as e:
        print(f"Error fetching leaderboard data: {e}", file=sys.stderr)
        sys.exit(1)


def display_leaderboard(data, board_type, top_n=None):
    """Display the leaderboard for the specified board type."""
    # Find the requested board in the leaderboards list
    board_data = None
    for board in data.get("leaderboards", []):
        if board.get("name") == board_type:
            board_data = board.get("results", [])
            break
    
    if board_data is None:
        available_boards = [b.get("name") for b in data.get("leaderboards", [])]
        print(f"Error: Board '{board_type}' not found. Available boards: {available_boards}", file=sys.stderr)
        sys.exit(1)
    
    if top_n is not None:
        board_data = board_data[:top_n]
    
    print(f"SWE Bench Leaderboard - {board_type}")
    print("=" * 50)
    
    for i, entry in enumerate(board_data, 1):
        name = entry.get("name", "N/A")
        resolved = entry.get("resolved", 0)
        print(f"{i:2d}. {name}: {resolved:.1f}%")
    
    print()


def main():
    parser = argparse.ArgumentParser(description="Fetch SWE Bench leaderboard data")
    parser.add_argument("--board", required=True,
                       help="Type of leaderboard to display (e.g., Verified, Lite, Multimodal)")
    parser.add_argument("--top", type=int, 
                       help="Show top N entries (optional)")
    
    args = parser.parse_args()
    
    data = fetch_leaderboard_data()
    display_leaderboard(data, args.board, args.top)


if __name__ == "__main__":
    main()
