#!/usr/bin/env python3
"""LinkedIn reference-finder helper.

This script does not log in to LinkedIn or scrape data.
It automates ranking and outreach drafting from a CSV you provide manually.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class Prospect:
    name: str
    title: str
    company: str
    location: str
    profile_url: str
    mutual_connections: int
    alumni_match: bool
    shared_keywords: int

    @classmethod
    def from_row(cls, row: dict) -> "Prospect":
        return cls(
            name=row.get("name", "").strip(),
            title=row.get("title", "").strip(),
            company=row.get("company", "").strip(),
            location=row.get("location", "").strip(),
            profile_url=row.get("profile_url", "").strip(),
            mutual_connections=int(row.get("mutual_connections", 0) or 0),
            alumni_match=str(row.get("alumni_match", "")).strip().lower() in {"1", "true", "yes", "y"},
            shared_keywords=int(row.get("shared_keywords", 0) or 0),
        )


def score(p: Prospect) -> int:
    """Weighted score for outreach priority."""
    total = 0
    total += min(p.mutual_connections, 10) * 5
    total += 15 if p.alumni_match else 0
    total += min(p.shared_keywords, 5) * 4

    senior_terms = {"manager", "lead", "director", "head", "principal", "vp"}
    title_lower = p.title.lower()
    total += 8 if any(term in title_lower for term in senior_terms) else 0

    return total


def make_message(p: Prospect, role: str, your_name: str) -> str:
    intro = f"Hi {p.name}, I came across your profile"
    bridge_parts = []

    if p.alumni_match:
        bridge_parts.append("as a fellow alum")
    if p.mutual_connections:
        bridge_parts.append(f"through {p.mutual_connections} shared connection(s)")
    if p.company:
        bridge_parts.append(f"while researching {p.company}")

    if bridge_parts:
        intro += " " + " ".join(bridge_parts)

    return (
        f"{intro}. Your experience as {p.title or 'a professional'} stood out to me. "
        f"I'm applying for {role} opportunities and would really value a brief conversation "
        f"to understand your team and ask for guidance on a possible referral/reference if appropriate. "
        f"Thanks for your time — {your_name}"
    )


def load_csv(path: Path) -> List[Prospect]:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [Prospect.from_row(row) for row in reader]


def write_ranked_csv(path: Path, ranked: List[tuple[Prospect, int]]):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "rank",
                "score",
                "name",
                "title",
                "company",
                "location",
                "profile_url",
                "mutual_connections",
                "alumni_match",
                "shared_keywords",
            ]
        )
        for rank, (p, s) in enumerate(ranked, start=1):
            writer.writerow(
                [
                    rank,
                    s,
                    p.name,
                    p.title,
                    p.company,
                    p.location,
                    p.profile_url,
                    p.mutual_connections,
                    p.alumni_match,
                    p.shared_keywords,
                ]
            )


def write_messages(path: Path, ranked: List[tuple[Prospect, int]], role: str, your_name: str):
    with path.open("w", encoding="utf-8") as f:
        f.write("# Outreach Drafts\n\n")
        for idx, (p, s) in enumerate(ranked, start=1):
            f.write(f"## {idx}. {p.name} (score: {s})\n")
            if p.profile_url:
                f.write(f"Profile: {p.profile_url}\n\n")
            f.write(make_message(p, role=role, your_name=your_name) + "\n\n")




def preview_to_stdout(ranked: List[tuple[Prospect, int]], role: str, your_name: str) -> None:
    print("\n=== Preview: Top Prospects ===")
    for idx, (p, s) in enumerate(ranked, start=1):
        print(f"{idx}. {p.name} | {p.title} | {p.company} | score={s}")

    if ranked:
        p, s = ranked[0]
        print("\n=== Preview: Example Message (Top Prospect) ===")
        print(f"Prospect: {p.name} (score: {s})")
        print(make_message(p, role=role, your_name=your_name))

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Rank LinkedIn prospects and generate personalized outreach drafts "
            "from a manually curated CSV."
        )
    )
    parser.add_argument("input", type=Path, help="Input CSV of prospects")
    parser.add_argument(
        "--role",
        required=True,
        help="Target role you're seeking (example: 'Backend Engineer')",
    )
    parser.add_argument("--your-name", required=True, help="Your name for the message signature")
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        help="How many top prospects to include in outputs (default: 20)",
    )
    parser.add_argument(
        "--out-csv",
        type=Path,
        default=Path("ranked_prospects.csv"),
        help="Output ranked CSV path",
    )
    parser.add_argument(
        "--out-md",
        type=Path,
        default=Path("outreach_messages.md"),
        help="Output markdown message drafts path",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Print a quick terminal preview of top matches and one sample message",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    prospects = load_csv(args.input)
    ranked = sorted(((p, score(p)) for p in prospects), key=lambda item: item[1], reverse=True)
    top_ranked = ranked[: args.top]

    write_ranked_csv(args.out_csv, top_ranked)
    write_messages(args.out_md, top_ranked, role=args.role, your_name=args.your_name)

    print(f"Loaded prospects: {len(prospects)}")
    print(f"Saved ranked list to: {args.out_csv}")
    print(f"Saved outreach drafts to: {args.out_md}")

    if args.preview:
        preview_to_stdout(top_ranked, role=args.role, your_name=args.your_name)


if __name__ == "__main__":
    main()
