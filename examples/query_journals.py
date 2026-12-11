#!/usr/bin/env python3
"""Query the 7,500-record biomedical open-access journal dataset.

Standard library only: csv, json, argparse. No installation step.

Examples:
  python3 examples/query_journals.py --specialty biostatistics --limit 5
  python3 examples/query_journals.py --no-apc --country BR --limit 10
  python3 examples/query_journals.py --query "3d printing" --json
  python3 examples/query_journals.py --specialty 医学 --no-apc --json

Matching rules:
  * --specialty accepts one of the 41 subject slugs, or an English/Chinese
    subject label (case-insensitive). Multi-subject journals match when any of
    their subjects matches.
  * --no-apc keeps only journals explicitly recorded as charging no APC
    (apc_status = no_apc). Journals with unknown APC status are excluded.
  * --country accepts an ISO 3166-1 alpha-2 code such as GB, US, IN, BR.
  * --query is a case-insensitive substring of the journal title.

Results are ordered by title, never by any quality or citation metric.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
JOURNALS_CSV = DATA_DIR / "biomedical_oa_journals_7500.csv"
SPECIALTIES_CSV = DATA_DIR / "specialties_41.csv"


def load_specialties() -> dict[str, dict]:
    with SPECIALTIES_CSV.open(encoding="utf-8", newline="") as handle:
        return {row["specialty_slug"]: row for row in csv.DictReader(handle)}


def resolve_specialty(value: str, specialties: dict[str, dict]) -> str:
    needle = value.strip().lower()
    if needle in specialties:
        return needle
    for slug, row in specialties.items():
        if needle in {row["specialty"].lower(), row["specialty_zh"].lower()}:
            return slug
    valid = ", ".join(sorted(specialties))
    print(f"error: unknown specialty {value!r}\nvalid slugs: {valid}", file=sys.stderr)
    raise SystemExit(2)


def split_pipe(value: str) -> list[str]:
    return [item for item in value.split("|") if item]


def matches(row: dict, specialty: str | None, no_apc: bool, country: str | None, query: str | None) -> bool:
    if specialty and specialty not in split_pipe(row["all_specialty_slugs"]):
        return False
    if no_apc and row["apc_status"] != "no_apc":
        return False
    if country and row["country"].upper() != country.upper():
        return False
    if query and query.lower() not in row["title"].lower():
        return False
    return True


def to_json_record(row: dict) -> dict:
    return {
        "slug": row["slug"],
        "title": row["title"],
        "issn": row["issn"] or None,
        "eissn": row["eissn"] or None,
        "publisher": row["publisher"] or None,
        "country": row["country"] or None,
        "languages": split_pipe(row["languages"]),
        "license": row["license"] or None,
        "specialty": row["specialty"],
        "specialty_slug": row["specialty_slug"],
        "specialty_slugs": split_pipe(row["all_specialty_slugs"]),
        "specialties": split_pipe(row["all_specialties"]),
        "specialties_zh": split_pipe(row["all_specialties_zh"]),
        "apc_status": row["apc_status"],
        "apc_free": None if row["apc_status"] == "unknown" else row["apc_status"] == "no_apc",
        "works_count": int(row["works_count"]),
        "doaj_url": row["doaj_url"] or None,
        "openalex_id": row["openalex_id"] or None,
        "jikeyan_zh_url": row["jikeyan_zh_url"],
        "jikeyan_global_en_url": row["jikeyan_global_en_url"],
    }


def render_text(record: dict) -> str:
    issn = " / ".join(
        part for part in (
            f"ISSN {record['issn']}" if record["issn"] else "",
            f"eISSN {record['eissn']}" if record["eissn"] else "",
        ) if part
    ) or "ISSN not assigned"
    apc = {
        "no_apc": "No APC (explicitly recorded)",
        "apc": "APC applies",
        "unknown": "APC not recorded",
    }[record["apc_status"]]
    return "\n".join(
        [
            f"{record['title']}",
            f"  {issn} | {record['publisher'] or 'Publisher not listed'} | {record['country'] or '--'}",
            f"  Specialty: {', '.join(record['specialties'])}",
            f"  {apc} | Licence: {record['license'] or 'not specified'} | OpenAlex works: {record['works_count']}",
            f"  ZH: {record['jikeyan_zh_url']}",
            f"  EN: {record['jikeyan_global_en_url']}",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--specialty", help="subject slug or English/Chinese label, e.g. biostatistics or 医学")
    parser.add_argument("--no-apc", action="store_true", help="only journals explicitly recorded as charging no APC")
    parser.add_argument("--country", help="ISO 3166-1 alpha-2 country code, e.g. GB")
    parser.add_argument("--query", help="case-insensitive substring of the journal title")
    parser.add_argument("--limit", type=int, default=20, help="maximum rows to print; 0 means all (default: 20)")
    parser.add_argument("--json", action="store_true", help="print a JSON array instead of text")
    args = parser.parse_args()

    if args.limit < 0:
        parser.error("--limit must be 0 or greater")

    specialties = load_specialties()
    specialty = resolve_specialty(args.specialty, specialties) if args.specialty else None

    with JOURNALS_CSV.open(encoding="utf-8", newline="") as handle:
        rows = [
            row
            for row in csv.DictReader(handle)
            if matches(row, specialty, args.no_apc, args.country, args.query)
        ]

    rows.sort(key=lambda row: row["title"].casefold())
    total = len(rows)
    if args.limit:
        rows = rows[: args.limit]

    records = [to_json_record(row) for row in rows]

    if args.json:
        json.dump(
            {"total_matches": total, "returned": len(records), "journals": records},
            sys.stdout,
            ensure_ascii=False,
            indent=2,
        )
        sys.stdout.write("\n")
        return

    print(f"Matched {total} journals; showing {len(records)}. Source: DOAJ + OpenAlex open metadata.\n")
    for index, record in enumerate(records):
        if index:
            print()
        print(render_text(record))


if __name__ == "__main__":
    main()
