#!/usr/bin/env python3
"""CLI demo: print the Chinese brief without the web server.
Usage: python3 scripts/demo_cli.py   (mock if no COINGECKO_API_KEY)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import run_scan  # noqa: E402  (loads .env)

if __name__ == "__main__":
    print(run_scan()["brief_zh"])
