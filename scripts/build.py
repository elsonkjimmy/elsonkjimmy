"""Orchestrate full Living Identity profile build: fetch -> SVGs -> README."""

from __future__ import annotations

import argparse

from fetch_data import fetch_and_save
from generate_cards import generate_all as generate_cards
from generate_constellation import generate as generate_constellation
from generate_hero import generate as generate_hero
from generate_readme import generate as generate_readme
from generate_timeline import generate as generate_timeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Build @elsonkjimmy Living Identity profile assets.")
    parser.add_argument("--skip-fetch", action="store_true", help="Reuse cached data/profile.json.")
    args = parser.parse_args()

    if not args.skip_fetch:
        fetch_and_save()

    generate_hero()
    generate_constellation()
    generate_timeline()
    generate_cards()
    generate_readme()
    print("[done] All Living Identity assets and README generated cleanly.")


if __name__ == "__main__":
    main()
