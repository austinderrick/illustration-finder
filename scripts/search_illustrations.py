#!/usr/bin/env python3
"""
Search the illustration bank by keyword or theme.

Usage:
  python3 search_illustrations.py "resilience failure" [--limit 5] [--db ~/.claude/illustration-bank.md]

Scoring: each query term matched in title (+3), themes (+2), or content (+1).
Returns entries sorted by relevance score, highest first.
"""

import argparse
import re
import sys
from pathlib import Path

DEFAULT_DB = Path.home() / ".claude" / "illustration-bank.md"


def parse_args():
    p = argparse.ArgumentParser(description="Search the illustration bank.")
    p.add_argument("query", help="Keywords or themes to search for")
    p.add_argument("--limit", type=int, default=5, help="Max results to return (default: 5)")
    p.add_argument("--db", default=str(DEFAULT_DB),
                   help=f"Path to the illustration bank file (default: {DEFAULT_DB})")
    return p.parse_args()


def parse_entries(text: str) -> list[dict]:
    """Split the bank file into individual entries."""
    blocks = re.split(r'\n---\n', text)
    entries = []
    for block in blocks:
        title_match = re.search(r'^## (.+)$', block, re.MULTILINE)
        if not title_match:
            continue

        type_match = re.search(r'\*\*Type:\*\* (\w+)', block)
        themes_match = re.search(r'\*\*Themes:\*\* (.+)', block)
        date_match = re.search(r'\*\*Added:\*\* (.+)', block)
        source_match = re.search(r'\*\*Source:\*\* (.+)', block)

        # Content is everything after the metadata block
        content = re.sub(r'\*\*(?:Type|Themes|Added|Source):\*\*.*\n?', '', block)
        content = re.sub(r'^## .+\n?', '', content, flags=re.MULTILINE).strip()

        entries.append({
            "title": title_match.group(1).strip(),
            "type": type_match.group(1) if type_match else "",
            "themes": themes_match.group(1).strip() if themes_match else "",
            "date": date_match.group(1).strip() if date_match else "",
            "source": source_match.group(1).strip() if source_match else "",
            "content": content,
        })
    return entries


def score_entry(entry: dict, terms: list[str]) -> int:
    """Score an entry against query terms. Higher = more relevant."""
    score = 0
    title_lower = entry["title"].lower()
    themes_lower = entry["themes"].lower()
    content_lower = entry["content"].lower()
    for term in terms:
        if term in title_lower:
            score += 3
        if term in themes_lower:
            score += 2
        if term in content_lower:
            score += 1
    return score


def format_result(entry: dict, rank: int) -> str:
    snippet = entry["content"][:200].replace("\n", " ").strip()
    if len(entry["content"]) > 200:
        snippet += "..."
    source_line = f"\n  Source: {entry['source']}" if entry["source"] else ""
    return (
        f"{rank}. [{entry['type'].upper()}] {entry['title']}\n"
        f"  Themes: {entry['themes']}{source_line}\n"
        f"  \"{snippet}\"\n"
    )


def main():
    args = parse_args()
    db_path = Path(args.db)

    if not db_path.exists():
        print(f"No illustration bank found at {db_path}")
        print("Add your first entry with: add_illustration.py --help")
        sys.exit(0)

    text = db_path.read_text(encoding="utf-8")
    entries = parse_entries(text)

    if not entries:
        print("Illustration bank is empty. Add entries with add_illustration.py.")
        sys.exit(0)

    terms = [t.lower() for t in args.query.split()]
    scored = [(score_entry(e, terms), e) for e in entries]
    scored = [(s, e) for s, e in scored if s > 0]
    scored.sort(key=lambda x: -x[0])

    if not scored:
        print(f'No illustrations found matching: "{args.query}"')
        sys.exit(0)

    top = scored[:args.limit]
    print(f'Found {len(scored)} match(es) for "{args.query}" — showing top {len(top)}:\n')
    for i, (_, entry) in enumerate(top, 1):
        print(format_result(entry, i))


if __name__ == "__main__":
    main()
