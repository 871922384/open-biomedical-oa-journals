#!/usr/bin/env python3
"""Refresh the bibliographic enrichment snapshot used by build_dataset.py.

The canonical snapshot in oa-medical-journals-7500.json deliberately keeps only
directory/OA/APC/discipline fields. This repository additionally publishes
publisher, country, languages, licence, DOAJ URL and OpenAlex ID. Those values
come from the official public catalog that powers https://jikeyan.cn/journals/
and https://global.jikeyan.cn/en/journals/:

    https://jikeyan.cn/api/catalog/oa-journals.json

This script fetches that catalog, checks that it covers exactly the same 7,500
slugs and agrees on every shared field, then writes
data/source/catalog_enrichment.jsonl (one object per journal, keyed by slug).

Network use is explicit and opt-in. Normal builds never fetch anything.

Usage:
  python3 scripts/refresh_catalog_enrichment.py
  python3 scripts/refresh_catalog_enrichment.py --input /path/to/catalog.json
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_DIR = REPO_ROOT / "data" / "source"
SOURCE_JSON = SOURCE_DIR / "oa-medical-journals-7500.json"
OUTPUT_JSONL = SOURCE_DIR / "catalog_enrichment.jsonl"
META_JSON = SOURCE_DIR / "catalog_enrichment.meta.json"
CATALOG_URL = "https://jikeyan.cn/api/catalog/oa-journals.json"
FIELDS = [
    "slug",
    "title",
    "issn",
    "eissn",
    "publisher",
    "country",
    "languages",
    "license",
    "doaj_url",
    "openalex_id",
    "has_apc",
]


def fail(message: str) -> None:
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def fetch(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "open-biomedical-oa-journals/1.0 (+https://github.com/871922384/open-biomedical-oa-journals)"
        },
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="use a local catalog JSON instead of fetching")
    args = parser.parse_args()

    source = read_json(SOURCE_JSON)
    catalog = read_json(args.input) if args.input else fetch(CATALOG_URL)

    journals = source.get("journals")
    entries = catalog.get("journals")
    if not isinstance(journals, list) or not isinstance(entries, list):
        fail("unexpected JSON shape")

    source_by_slug = {item["slug"]: item for item in journals}
    if len(entries) != len(source_by_slug):
        fail(f"catalog has {len(entries)} records, source has {len(source_by_slug)}")

    output = []
    for entry in entries:
        slug = entry.get("slug")
        if slug not in source_by_slug:
            fail(f"catalog contains unknown slug {slug!r}")
        expected = source_by_slug[slug]
        for field in ("title", "issn", "eissn", "subjects", "has_apc", "works_count"):
            if entry.get(field) != expected.get(field):
                fail(f"{slug}: shared field {field} differs from the canonical snapshot")
        output.append({field: entry.get(field) for field in FIELDS})

    if {item["slug"] for item in output} != set(source_by_slug):
        fail("catalog does not cover the full canonical slug set")

    output.sort(key=lambda item: item["slug"])
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    with OUTPUT_JSONL.open("w", encoding="utf-8") as handle:
        for item in output:
            handle.write(json.dumps(item, ensure_ascii=False, separators=(",", ":")))
            handle.write("\n")

    meta = {
        "source_url": None if args.input else CATALOG_URL,
        "input_file": str(args.input) if args.input else None,
        "fetched_on": date.today().isoformat(),
        "catalog_generated_at": catalog.get("generated_at"),
        "catalog_harvested_at": catalog.get("harvested_at"),
        "record_count": len(output),
        "fields": FIELDS,
    }
    META_JSON.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"wrote {OUTPUT_JSONL.relative_to(REPO_ROOT)} ({len(output)} records)")
    print(f"wrote {META_JSON.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
