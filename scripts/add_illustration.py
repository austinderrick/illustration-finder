#!/usr/bin/env python3
"""
Add an illustration entry to the bank.

Usage:
  python3 add_illustration.py \\
    --title "The Excel No One Could Read" \\
    --type story \\
    --themes "data,problem-solving,AI" \\
    --content "A client had a spreadsheet where payment status was stored as cell background color..." \\
    [--source "Personal experience, March 2026"] \\
    [--db ~/.claude/illustration-bank.md]
"""

import argparse
from datetime import date
from pathlib import Path

DEFAULT_DB = Path.home() / ".claude" / "illustration-bank.md"

VALID_TYPES = ("story", "quote", "analogy", "stat", "example")


def parse_args():
    p = argparse.ArgumentParser(description="Add an illustration to the bank.")
    p.add_argument("--title", required=True, help="Short title for the illustration")
    p.add_argument("--type", required=True, choices=VALID_TYPES,
                   help="Entry type: story | quote | analogy | stat | example")
    p.add_argument("--themes", required=True,
                   help="Comma-separated themes/keywords (e.g. 'AI,data,problem-solving')")
    p.add_argument("--content", required=True, help="The full illustration text")
    p.add_argument("--source", default="",
                   help="Where it came from (personal experience, book title, URL, etc.)")
    p.add_argument("--db", default=str(DEFAULT_DB),
                   help=f"Path to the illustration bank file (default: {DEFAULT_DB})")
    return p.parse_args()


def format_entry(title: str, type_: str, themes_str: str, content: str, source: str = "") -> str:
    themes = ", ".join(t.strip() for t in themes_str.split(","))
    source_line = f"**Source:** {source}\n" if source else ""
    return (
        f"\n---\n\n"
        f"## {title}\n\n"
        f"**Type:** {type_}  \n"
        f"**Themes:** {themes}  \n"
        f"**Added:** {date.today().isoformat()}  \n"
        f"{source_line}"
        f"\n{content}\n"
    )


def main():
    args = parse_args()
    db_path = Path(args.db)

    if not db_path.exists():
        db_path.parent.mkdir(parents=True, exist_ok=True)
        db_path.write_text(
            "# Illustration Bank\n\n"
            "A growing library of stories, quotes, analogies, and examples "
            "for use in writing.\n",
            encoding="utf-8",
        )
        print(f"Created new illustration bank at {db_path}")

    entry = format_entry(args.title, args.type, args.themes, args.content, args.source)
    with db_path.open("a", encoding="utf-8") as f:
        f.write(entry)

    print(f'Added: "{args.title}" ({args.type}) → {db_path}')


if __name__ == "__main__":
    main()
