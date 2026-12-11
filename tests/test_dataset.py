#!/usr/bin/env python3
"""Automated checks for the published dataset and its documentation.

Run with:
    python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data"
CSV_PATH = DATA / "biomedical_oa_journals_7500.csv"
JSONL_PATH = DATA / "biomedical_oa_journals_7500.jsonl"
NO_APC_PATH = DATA / "no_apc_biomedical_journals.csv"
SPECIALTIES_PATH = DATA / "specialties_41.csv"
MANIFEST_PATH = DATA / "manifest.json"
SOURCE_PATH = DATA / "source" / "oa-medical-journals-7500.json"
QUERY_PY = REPO / "examples" / "query_journals.py"

EXPECTED_COLUMNS = [
    "slug",
    "title",
    "issn",
    "eissn",
    "publisher",
    "country",
    "languages",
    "license",
    "specialty",
    "specialty_slug",
    "all_specialty_slugs",
    "all_specialties",
    "all_specialties_zh",
    "apc_status",
    "apc_free",
    "works_count",
    "doaj_url",
    "openalex_id",
    "jikeyan_zh_url",
    "jikeyan_global_en_url",
]

EXPECTED_SPECIALTY_COLUMNS = [
    "specialty_slug",
    "specialty",
    "specialty_zh",
    "journal_count",
    "apc_count",
    "no_apc_count",
    "unknown_apc_count",
    "jikeyan_zh_url",
    "jikeyan_global_en_url",
]

JOURNAL_ZH = re.compile(r"^https://jikeyan\.cn/journals/[a-z0-9-]+/$")
JOURNAL_EN = re.compile(r"^https://global\.jikeyan\.cn/en/journals/[a-z0-9-]+/$")
SUBJECT_ZH = re.compile(r"^https://jikeyan\.cn/journals/subject/[a-z0-9-]+/$")
SUBJECT_EN = re.compile(r"^https://global\.jikeyan\.cn/en/journals/subject/[a-z0-9-]+/$")


def read_csv(path: Path) -> tuple[list[str], list[dict]]:
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


class DatasetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.header, cls.rows = read_csv(CSV_PATH)
        cls.by_slug = {row["slug"]: row for row in cls.rows}
        with JSONL_PATH.open(encoding="utf-8") as handle:
            cls.jsonl = [json.loads(line) for line in handle if line.strip()]
        cls.json_by_slug = {record["slug"]: record for record in cls.jsonl}
        cls.specialty_header, cls.specialties = read_csv(SPECIALTIES_PATH)
        _, cls.no_apc = read_csv(NO_APC_PATH)

    # --- Core record counts -------------------------------------------------

    def test_csv_has_exactly_7500_unique_records(self):
        self.assertEqual(len(self.rows), 7500)
        self.assertEqual(len(self.by_slug), 7500)
        self.assertEqual(self.header, EXPECTED_COLUMNS)

    def test_jsonl_has_exactly_7500_valid_records(self):
        self.assertEqual(len(self.jsonl), 7500)
        self.assertEqual(len(self.json_by_slug), 7500)

    def test_no_empty_titles(self):
        self.assertTrue(all(row["title"].strip() for row in self.rows))
        self.assertTrue(all(record["title"].strip() for record in self.jsonl))

    def test_csv_and_jsonl_agree(self):
        self.assertEqual(set(self.by_slug), set(self.json_by_slug))
        for slug, row in self.by_slug.items():
            record = self.json_by_slug[slug]
            self.assertEqual(row["title"], record["title"], slug)
            self.assertEqual(row["apc_status"], record["apc_status"], slug)
            self.assertEqual(row["specialty_slug"], record["specialty_slug"], slug)
            self.assertEqual(row["jikeyan_zh_url"], record["jikeyan_zh_url"], slug)
            self.assertEqual(row["jikeyan_global_en_url"], record["jikeyan_global_en_url"], slug)
            self.assertEqual(
                int(row["works_count"]), record["works_count"], slug
            )

    def test_every_record_has_an_identifier_and_a_specialty(self):
        for row in self.rows:
            self.assertTrue(row["issn"] or row["eissn"], row["slug"])
            self.assertTrue(row["all_specialty_slugs"], row["slug"])
            self.assertTrue(row["openalex_id"].startswith("https://openalex.org/"), row["slug"])

    # --- APC semantics ------------------------------------------------------

    def test_apc_status_domain(self):
        statuses = {row["apc_status"] for row in self.rows}
        self.assertEqual(statuses, {"apc", "no_apc", "unknown"})
        counter = Counter(row["apc_status"] for row in self.rows)
        self.assertEqual(counter["apc"], 3505)
        self.assertEqual(counter["no_apc"], 1582)
        self.assertEqual(counter["unknown"], 2413)

    def test_no_apc_file_is_exact_and_consistent(self):
        self.assertEqual(len(self.no_apc), 1582)
        self.assertEqual(self.no_apc[0].keys(), self.by_slug[self.no_apc[0]["slug"]].keys())
        expected = {row["slug"] for row in self.rows if row["apc_status"] == "no_apc"}
        self.assertEqual({row["slug"] for row in self.no_apc}, expected)
        for row in self.no_apc:
            self.assertEqual(row["apc_status"], "no_apc")
            self.assertEqual(row["apc_free"], "true")
            self.assertTrue(row["title"].strip())

    def test_unknown_status_is_never_marked_free(self):
        for row in self.rows:
            if row["apc_status"] == "unknown":
                self.assertEqual(row["apc_free"], "unknown")
            elif row["apc_status"] == "apc":
                self.assertEqual(row["apc_free"], "false")

    # --- Specialty aggregate ------------------------------------------------

    def test_specialties_are_complete(self):
        self.assertEqual(len(self.specialties), 41)
        self.assertEqual(self.specialty_header, EXPECTED_SPECIALTY_COLUMNS)
        slugs = [row["specialty_slug"] for row in self.specialties]
        self.assertEqual(len(set(slugs)), 41)
        self.assertTrue(all(int(row["journal_count"]) > 0 for row in self.specialties))
        self.assertEqual(
            sum(int(row["journal_count"]) for row in self.specialties), 16081
        )
        # No-APC specialty counts are assignments, not unique titles: a journal
        # with three subjects contributes to three rows.
        expected_no_apc_mentions = sum(
            len(row["all_specialty_slugs"].split("|"))
            for row in self.rows
            if row["apc_status"] == "no_apc"
        )
        self.assertEqual(
            sum(int(row["no_apc_count"]) for row in self.specialties),
            expected_no_apc_mentions,
        )
        for row in self.specialties:
            total = (
                int(row["apc_count"])
                + int(row["no_apc_count"])
                + int(row["unknown_apc_count"])
            )
            self.assertEqual(total, int(row["journal_count"]), row["specialty_slug"])
            self.assertRegex(row["jikeyan_zh_url"], SUBJECT_ZH)
            self.assertRegex(row["jikeyan_global_en_url"], SUBJECT_EN)

    def test_specialty_counts_match_journal_rows(self):
        counts = Counter()
        no_apc_counts = Counter()
        for row in self.rows:
            for slug in row["all_specialty_slugs"].split("|"):
                counts[slug] += 1
                if row["apc_status"] == "no_apc":
                    no_apc_counts[slug] += 1
        for row in self.specialties:
            self.assertEqual(int(row["journal_count"]), counts[row["specialty_slug"]])
            self.assertEqual(int(row["no_apc_count"]), no_apc_counts[row["specialty_slug"]])

    def test_each_journal_links_match_the_verified_site_routes(self):
        for row in self.rows:
            self.assertRegex(row["jikeyan_zh_url"], JOURNAL_ZH, row["slug"])
            self.assertRegex(row["jikeyan_global_en_url"], JOURNAL_EN, row["slug"])
            self.assertNotIn("/journals/specialty/", row["jikeyan_zh_url"])
            self.assertNotIn("/journals/specialty/", row["jikeyan_global_en_url"])

    # --- Query CLI ----------------------------------------------------------

    def test_query_cli_no_apc_json(self):
        result = subprocess.run(
            [sys.executable, str(QUERY_PY), "--no-apc", "--limit", "5", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["total_matches"], 1582)
        self.assertEqual(payload["returned"], 5)
        self.assertEqual(len(payload["journals"]), 5)
        for record in payload["journals"]:
            self.assertEqual(record["apc_status"], "no_apc")
            self.assertTrue(record["apc_free"])
            self.assertRegex(record["jikeyan_zh_url"], JOURNAL_ZH)
            self.assertRegex(record["jikeyan_global_en_url"], JOURNAL_EN)
            self.assertTrue(record["title"].strip())

    def test_query_cli_specialty_and_country_filters(self):
        result = subprocess.run(
            [
                sys.executable,
                str(QUERY_PY),
                "--specialty",
                "biostatistics",
                "--limit",
                "3",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(payload["total_matches"], 83)
        self.assertTrue(
            all("biostatistics" in item["specialty_slugs"] for item in payload["journals"])
        )

        result = subprocess.run(
            [sys.executable, str(QUERY_PY), "--country", "BR", "--limit", "0", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(result.stdout)
        self.assertGreater(payload["total_matches"], 0)
        self.assertTrue(all(item["country"] == "BR" for item in payload["journals"]))

    # --- Documentation contract ---------------------------------------------

    def test_readme_specialty_table_matches_csv(self):
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        block = readme.split("<!-- BEGIN SPECIALTIES TABLE", 1)[1]
        block = block.split("<!-- END SPECIALTIES TABLE", 1)[0]
        parsed = []
        for line in block.splitlines():
            if not line.startswith("| "):
                continue
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) < 6 or cells[0] in {"#", "---:"} or not cells[0].isdigit():
                continue
            parsed.append(cells)
        self.assertEqual(len(parsed), 41)
        expected = {
            row["specialty_slug"]: row for row in self.specialties
        }
        for cells in parsed:
            _, english, chinese, journals, no_apc, links = cells[:6]
            row = next(
                item
                for item in expected.values()
                if item["specialty"] == english and item["specialty_zh"] == chinese
            )
            self.assertEqual(journals, row["journal_count"])
            self.assertEqual(no_apc, row["no_apc_count"])
            self.assertIn(row["jikeyan_zh_url"], links)
            self.assertIn(row["jikeyan_global_en_url"], links)
            self.assertNotIn("/journals/specialty/", links)

    def test_readme_has_eight_language_guides(self):
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        for label in ("中文", "English", "日本語", "Español", "Deutsch", "한국어", "Français", "Português"):
            self.assertIn(label, readme)
        for path in (
            "https://jikeyan.cn/journals/",
            "https://jikeyan.cn/en/journals/",
            "https://jikeyan.cn/ja/journals/",
            "https://jikeyan.cn/es/journals/",
            "https://jikeyan.cn/de/journals/",
            "https://jikeyan.cn/ko/journals/",
            "https://jikeyan.cn/fr/journals/",
            "https://jikeyan.cn/pt/journals/",
        ):
            self.assertIn(path, readme)

    def test_readme_documents_mcp_and_tools(self):
        readme = (REPO / "README.md").read_text(encoding="utf-8")
        self.assertIn("npx -y github:871922384/jikeyan-research-mcp", readme)
        self.assertIn("search_oa_medical_journals", readme)
        self.assertIn("examples/query_journals.py", readme)
        self.assertIn("examples/query_journals.R", readme)
        self.assertIn("CC-BY-4.0", readme)

    def test_dataset_card_frontmatter(self):
        card = (REPO / "DATASET_CARD.md").read_text(encoding="utf-8")
        self.assertTrue(card.startswith("---\n"))
        frontmatter = card.split("---", 2)[1]
        self.assertIn("license: cc-by-4.0", frontmatter)
        self.assertIn("task_categories:", frontmatter)
        self.assertIn("language:", frontmatter)
        self.assertIn("tags:", frontmatter)

    def test_citation_file(self):
        citation = (REPO / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn("cff-version: 1.2.0", citation)
        self.assertIn("type: dataset", citation)
        self.assertIn("license: CC-BY-4.0", citation)
        self.assertIn("version: \"1.0.0\"", citation)

    def test_license_is_dual(self):
        license_text = (REPO / "LICENSE").read_text(encoding="utf-8")
        self.assertIn("CC-BY-4.0", license_text)
        self.assertIn("MIT", license_text)
        self.assertIn("Permission is hereby granted", license_text)

    # --- Manifest -----------------------------------------------------------

    def test_manifest_checksums(self):
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self.assertEqual(manifest["counts"]["journals"], 7500)
        self.assertEqual(manifest["counts"]["specialties"], 41)
        self.assertEqual(manifest["counts"]["no_apc_journals"], 1582)
        self.assertEqual(manifest["counts"]["subject_mentions"], 16081)
        for name, info in manifest["files"].items():
            path = DATA / name
            self.assertTrue(path.exists(), name)
            self.assertEqual(path.stat().st_size, info["bytes"], name)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(digest, info["sha256"], name)

    def test_source_snapshot_is_intact(self):
        payload = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(payload["journal_count"], 7500)
        self.assertEqual(payload["subject_count"], 41)
        self.assertEqual(len(payload["journals"]), 7500)
        self.assertEqual(payload["license"], "CC-BY-4.0")
        self.assertEqual(payload["provenance"]["snapshot_date"], "2026-12-11")

    # --- Compliance ---------------------------------------------------------

    def test_no_forbidden_metric_columns(self):
        forbidden = {"impact_factor", "jcr", "jcr_quartile", "quartile", "citescore",
                     "cas_partition", "sci_zone", "doaj_seal"}
        self.assertFalse(forbidden & set(self.header))
        self.assertFalse(forbidden & set(self.specialty_header))

    def test_data_contains_no_metric_or_paywall_strings(self):
        corpus = "\n".join(
            [
                CSV_PATH.read_text(encoding="utf-8"),
                JSONL_PATH.read_text(encoding="utf-8"),
                NO_APC_PATH.read_text(encoding="utf-8"),
                SPECIALTIES_PATH.read_text(encoding="utf-8"),
            ]
        )
        patterns = [
            r"(?i)impact\s+factor",
            r"(?i)\bcitescore\b",
            r"\bJCR\b",
            r"中科院",
            r"(?i)\bquartile\b",
            r"(?i)\bQ[1-4]\b",
            r"(?i)sci[\s-]*hub",
            r"(?i)paywall",
        ]
        for pattern in patterns:
            self.assertIsNone(re.search(pattern, corpus), pattern)

    def test_documentation_mentions_metrics_only_in_negative_disclaimers(self):
        negation = re.compile(
            r"(?i)\b(no|not|never|without|excludes?|excluded|does not|do not|cannot)\b"
            r"|不含|不提供|不包含|不构成|不代表|不做|无"
        )
        patterns = [
            r"(?i)impact[\s-]*factor",
            r"\bJCR\b",
            r"(?i)\bcitescore\b",
            r"中科院",
            r"(?i)\bQ[1-4]\b",
            r"(?i)sci[\s-]*hub",
            r"(?i)paywall",
            r"\bPHI\b",
            r"(?i)\bdiagnos(is|e|tic)\b",
            r"(?i)endors",
            r"(?i)\b(best|top|leading|premier|world-class)\b[^\n]{0,25}\bjournals?\b",
        ]
        violations = []
        for relative in ("README.md", "DATASET_CARD.md", "CITATION.cff", "LICENSE"):
            path = REPO / relative
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                for pattern in patterns:
                    if re.search(pattern, line) and not negation.search(line):
                        violations.append(f"{relative}:{number}: {pattern}: {line.strip()[:120]}")
        self.assertEqual(violations, [], "\n".join(violations))


if __name__ == "__main__":
    unittest.main()
