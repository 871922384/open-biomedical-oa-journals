---
license: cc-by-4.0
language:
  - en
  - zh
  - ja
  - es
  - de
  - ko
  - fr
  - pt
task_categories:
  - text-retrieval
  - tabular-classification
tags:
  - open-access
  - biomedical
  - doaj
  - openalex
  - medical-journals
  - clinical-research
  - no-apc
  - open-data
  - mcp
  - dataset
pretty_name: Open Biomedical OA Journals (7,500 titles, 41 specialties)
size_categories:
  - 1K<n<10K
configs:
  - config_name: journals
    data_files:
      - split: train
        path: data/biomedical_oa_journals_7500.jsonl
  - config_name: specialties
    data_files:
      - split: train
        path: data/specialties_41.csv
---

# Dataset Card: Open Biomedical OA Journals

## Summary

A directory of **7,500 biomedical and clinical open-access journals** across **41 specialties**, compiled from public **DOAJ** and **OpenAlex** metadata (snapshot 2026-12-11). Each record carries title, ISSN/eISSN, publisher, country, languages, licence string, specialty slugs, APC status, OpenAlex source identifier, publication volume, and canonical first-party detail links.

- **1,582 journals** are explicitly recorded as charging no APC (`apc_status = no_apc`).
- **3,505 journals** are recorded as charging an APC.
- **2,413 journals** have unknown APC status and are never labelled free.

The dataset is bibliographic directory metadata only. It contains no full text, no commercial citation metric, no journal-ranking data, and no patient information.

## Files

| Path | Rows | Description |
|---|---:|---|
| `data/biomedical_oa_journals_7500.csv` | 7,500 | Flat UTF-8 table |
| `data/biomedical_oa_journals_7500.jsonl` | 7,500 | One JSON object per line, arrays preserved |
| `data/no_apc_biomedical_journals.csv` | 1,582 | Explicit no-APC subset |
| `data/specialties_41.csv` | 41 | Specialty aggregates and canonical links |
| `data/manifest.json` | — | Counts and SHA-256 checksums |

## Schema

CSV columns: `slug`, `title`, `issn`, `eissn`, `publisher`, `country`, `languages`, `license`, `specialty`, `specialty_slug`, `all_specialty_slugs`, `all_specialties`, `all_specialties_zh`, `apc_status`, `apc_free`, `works_count`, `doaj_url`, `openalex_id`, `jikeyan_zh_url`, `jikeyan_global_en_url`.

JSONL adds native arrays: `languages`, `specialty_slugs`, `specialties`, `specialties_zh`; `apc_free` is a boolean or `null`.

APC semantics:

- `no_apc` / `apc_free = true`: source explicitly records no article processing charge.
- `apc` / `apc_free = false`: source records an APC.
- `unknown` / `apc_free = null`: no reliable APC record; excluded from every no-APC filter.

## Intended uses

- Journal discovery by specialty, country, title, ISSN, or APC status.
- Offline lookup tables for clinical and systematic-review workflows.
- Retrieval-augmented generation and agent tooling over structured journal metadata.
- Building localized directory pages and dataset mirrors.

Not intended for: journal ranking, submission decisions without checking the official journal site, clinical diagnosis or treatment, or full-text access.

## Loading

```python
from datasets import load_dataset

journals = load_dataset("json", data_files="data/biomedical_oa_journals_7500.jsonl", split="train")
print(journals[0])
```

```python
import csv

with open("data/no_apc_biomedical_journals.csv", encoding="utf-8", newline="") as fh:
    rows = list(csv.DictReader(fh))
```

## Provenance

- DOAJ API: <https://doaj.org/api/search/journals/> — directory, ISSN, publisher, country, language, subject, licence and APC metadata.
- OpenAlex API: <https://api.openalex.org/sources> — ISSN-matched source identifiers and publication volume.
- Canonical frozen snapshot: `data/source/oa-medical-journals-7500.json` (version 2.0.0, CC-BY-4.0).
- Bibliographic enrichment: official public catalog at <https://jikeyan.cn/api/catalog/oa-journals.json>, snapshotted at `data/source/catalog_enrichment.jsonl`.
- Build: `python3 scripts/build_dataset.py`; tests: `python3 -m unittest discover -s tests -v`.

ISSN deduplication is applied upstream. Records without a DOAJ table-of-contents URL are OpenAlex-enriched fallbacks; their `doaj_url` is empty rather than guessed.

## Known limitations

- APC status is a snapshot, not a live fee quote; fees and waivers change.
- `languages = und` means undetermined in the source record.
- Licence strings are recorded as published; they are not legal advice.
- Specialty assignment follows source subject slugs; multi-subject journals appear in several specialties.
- Publisher names and country codes are displayed as recorded, without normalization beyond the upstream catalog.
- No metric field is present by design; do not infer one from `works_count`, which is publication volume only.

## Ethical and compliance notes

Public bibliographic metadata only. No personally identifiable information, no patient data, no PHI, no full text redistribution, no paywall circumvention, and no clinical recommendation. Inclusion does not imply endorsement by DOAJ, OpenAlex, any publisher, or any indexing service.

## Citation

See `CITATION.cff` and the BibTeX entry in `README.md`.

## Licence

Data and documentation: **CC-BY-4.0**. Code: **MIT**. See `LICENSE`.
