# Open Biomedical OA Journals

**7,500 open-access biomedical journals · 41 clinical specialties · 1,582 journals explicitly recorded as charging no APC · CC-BY-4.0 data**

A reproducible, dependency-free data package built from public **DOAJ** and **OpenAlex** metadata. It is designed for clinicians, biostatisticians, systematic-review teams, research-software developers, and AI/RAG agents that need a clean, offline journal directory with stable first-party links.

![journals](https://img.shields.io/badge/journals-7%2C500-1f6feb)
![specialties](https://img.shields.io/badge/specialties-41-2ea043)
![no--APC](https://img.shields.io/badge/no--APC-1%2C582-d29922)
![license](https://img.shields.io/badge/data-CC--BY--4.0-8250df)
![code](https://img.shields.io/badge/code-MIT-blue)

- Browsable directory (中文): <https://jikeyan.cn/journals/>
- Browsable directory (English): <https://jikeyan.cn/en/journals/>
- Global mirror: <https://global.jikeyan.cn/en/journals/>
- Companion MCP server: <https://github.com/871922384/jikeyan-research-mcp>

> This repository contains **bibliographic directory metadata only**. It does not contain journal full text, any commercial citation metric, any journal-ranking claim, or any patient information. See [Scope and compliance boundaries](#scope-and-compliance-boundaries).

---

## What is inside

| File | Rows | Purpose |
|---|---:|---|
| `data/biomedical_oa_journals_7500.csv` | 7,500 | Canonical UTF-8 table, one row per journal, all columns below |
| `data/biomedical_oa_journals_7500.jsonl` | 7,500 | One JSON object per line, ready for LLM / RAG / HuggingFace pipelines |
| `data/no_apc_biomedical_journals.csv` | 1,582 | Subset where `apc_status = no_apc` (explicitly recorded as no article processing charge) |
| `data/specialties_41.csv` | 41 | Per-specialty journal counts, no-APC counts, unknown-APC counts, canonical links |
| `data/manifest.json` | — | Counts, snapshot date, byte sizes and SHA-256 checksums |
| `data/source/` | — | Frozen input snapshots used by the build script |

Rows are sorted by `slug` for deterministic output. Journal counts are unique titles; specialty counts are subject assignments, so they sum to 16,081 rather than 7,500 because 3,782 journals carry more than one specialty.

### Columns

| Column | Meaning | Origin |
|---|---|---|
| `slug` | Stable site identifier | Source snapshot |
| `title` | Journal title as recorded | DOAJ / OpenAlex |
| `issn`, `eissn` | Print / electronic ISSN; empty when not assigned | DOAJ / OpenAlex |
| `publisher` | Publisher name as recorded | Public catalog enrichment |
| `country` | ISO 3166-1 alpha-2 country code | Public catalog enrichment |
| `languages` | Pipe-separated publication language codes; `und` = undetermined | Public catalog enrichment |
| `license` | Licence string as recorded, e.g. `CC BY`, `CC BY-NC` | DOAJ record |
| `specialty` | First subject label in English | Derived from `subjects` |
| `specialty_slug` | First subject slug | Derived from `subjects` |
| `all_specialty_slugs` | All subject slugs, pipe-separated | Derived from `subjects` |
| `all_specialties`, `all_specialties_zh` | All subject labels in English / Chinese | Derived from `subjects` |
| `apc_status` | `apc`, `no_apc`, or `unknown` | Derived from `has_apc` |
| `apc_free` | `true` only when `apc_status = no_apc`; otherwise `false` or `unknown` | Derived from `has_apc` |
| `works_count` | OpenAlex publication volume for the source | OpenAlex |
| `doaj_url` | DOAJ table-of-contents URL; empty for OpenAlex-only fallback records | DOAJ |
| `openalex_id` | OpenAlex source identifier | OpenAlex |
| `jikeyan_zh_url`, `jikeyan_global_en_url` | Canonical first-party detail pages | Site slug route |

`doaj_seal` is **not** included: the verified source snapshots do not contain a DOAJ Seal field, and this project does not invent fields. No impact-factor, JCR-quartile, CiteScore, or partition column exists anywhere in the data.

---

## Quick start

```bash
git clone https://github.com/871922384/open-biomedical-oa-journals.git
cd open-biomedical-oa-journals
```

Python, standard library only:

```bash
python3 examples/query_journals.py --specialty biostatistics --limit 5
python3 examples/query_journals.py --no-apc --country BR --limit 10
python3 examples/query_journals.py --query "3d printing" --json
```

R, base R only:

```bash
Rscript examples/query_journals.R --no-apc --limit 5
Rscript examples/query_journals.R --specialty oncology --country GB
```

Load the JSONL directly:

```python
import json

rows = [json.loads(line) for line in open("data/biomedical_oa_journals_7500.jsonl", encoding="utf-8")]
no_apc = [row for row in rows if row["apc_status"] == "no_apc"]
print(len(rows), len(no_apc))
```

---

## 8-language search guide / 8 语种检索导览

The directory pages are localized; the dataset itself keeps bibliographic values in their original language and uses English column names.

| Language | Directory | Short guide |
|---|---|---|
| 中文 | <https://jikeyan.cn/journals/> | 按 41 个学科、国家、刊名关键词与“免 APC”筛选；CSV 可直接用 Excel 打开，JSONL 适合检索与 RAG。 |
| English | <https://jikeyan.cn/en/journals/> | Filter by 41 specialties, country, title keyword and explicit no-APC status. CSV opens in any spreadsheet; JSONL is line-delimited for retrieval. |
| 日本語 | <https://jikeyan.cn/ja/journals/> | 41 分野・国・誌名キーワード・APC なしで絞り込めます。CSV は表計算ソフトで、JSONL は検索や RAG で利用できます。 |
| Español | <https://jikeyan.cn/es/journals/> | Filtre por 41 especialidades, país, palabra del título y estado sin APC. El CSV se abre en cualquier hoja de cálculo; el JSONL sirve para búsqueda y RAG. |
| Deutsch | <https://jikeyan.cn/de/journals/> | Filtern Sie nach 41 Fachgebieten, Land, Titelschlagwort und ausdrücklich APC-frei. CSV öffnet in jeder Tabellenkalkulation; JSONL eignet sich für Suche und RAG. |
| 한국어 | <https://jikeyan.cn/ko/journals/> | 41개 학문 분야, 국가, 제목 키워드, APC 없음 여부로 필터링합니다. CSV는 스프레드시트에서, JSONL은 검색과 RAG에서 사용합니다. |
| Français | <https://jikeyan.cn/fr/journals/> | Filtrez par 41 spécialités, pays, mot-clé du titre et statut « sans APC ». Le CSV s'ouvre dans un tableur ; le JSONL sert à la recherche et au RAG. |
| Português | <https://jikeyan.cn/pt/journals/> | Filtre por 41 especialidades, país, palavra do título e estado sem APC. O CSV abre em qualquer planilha; o JSONL serve para busca e RAG. |

---

## 41 specialties

Counts are **subject assignments**, not unique titles: 3,782 journals carry more than one specialty, so the column totals 16,081 assignments while the dataset holds 7,500 unique journals. The 1,582 unique no-APC titles likewise contribute 1,935 no-APC assignments. Each row links to the verified Chinese and English subject pages (`/journals/subject/<slug>/`, `/en/journals/subject/<slug>/`).

<!-- BEGIN SPECIALTIES TABLE (generated by scripts/build_dataset.py) -->
| # | Specialty | 学科 | Journals | No-APC | Links |
|---:|---|---|---:|---:|---|
| 1 | Medicine | 医学 | 2529 | 756 | [中文](https://jikeyan.cn/journals/subject/medicine/) · [EN](https://global.jikeyan.cn/en/journals/subject/medicine/) |
| 2 | Genetics | 遗传学 | 1216 | 20 | [中文](https://jikeyan.cn/journals/subject/genetics/) · [EN](https://global.jikeyan.cn/en/journals/subject/genetics/) |
| 3 | Public Health | 公共卫生 | 1138 | 92 | [中文](https://jikeyan.cn/journals/subject/public-health/) · [EN](https://global.jikeyan.cn/en/journals/subject/public-health/) |
| 4 | Microbiology | 微生物学 | 791 | 34 | [中文](https://jikeyan.cn/journals/subject/microbiology/) · [EN](https://global.jikeyan.cn/en/journals/subject/microbiology/) |
| 5 | Surgery | 外科学 | 751 | 106 | [中文](https://jikeyan.cn/journals/subject/surgery/) · [EN](https://global.jikeyan.cn/en/journals/subject/surgery/) |
| 6 | Pharmacology | 药理学 | 666 | 74 | [中文](https://jikeyan.cn/journals/subject/pharmacology/) · [EN](https://global.jikeyan.cn/en/journals/subject/pharmacology/) |
| 7 | Nursing | 护理学 | 650 | 114 | [中文](https://jikeyan.cn/journals/subject/nursing/) · [EN](https://global.jikeyan.cn/en/journals/subject/nursing/) |
| 8 | Biomedical Research | 生物医学研究 | 615 | 15 | [中文](https://jikeyan.cn/journals/subject/biomedical-research/) · [EN](https://global.jikeyan.cn/en/journals/subject/biomedical-research/) |
| 9 | Oncology | 肿瘤学 | 598 | 50 | [中文](https://jikeyan.cn/journals/subject/oncology/) · [EN](https://global.jikeyan.cn/en/journals/subject/oncology/) |
| 10 | Pediatrics | 儿科学 | 555 | 72 | [中文](https://jikeyan.cn/journals/subject/pediatrics/) · [EN](https://global.jikeyan.cn/en/journals/subject/pediatrics/) |
| 11 | Neurology | 神经病学 | 537 | 36 | [中文](https://jikeyan.cn/journals/subject/neurology/) · [EN](https://global.jikeyan.cn/en/journals/subject/neurology/) |
| 12 | Infectious Diseases | 传染病学 | 483 | 13 | [中文](https://jikeyan.cn/journals/subject/infectious-diseases/) · [EN](https://global.jikeyan.cn/en/journals/subject/infectious-diseases/) |
| 13 | Dentistry | 口腔医学 | 411 | 96 | [中文](https://jikeyan.cn/journals/subject/dentistry/) · [EN](https://global.jikeyan.cn/en/journals/subject/dentistry/) |
| 14 | Psychiatry | 精神病学 | 371 | 76 | [中文](https://jikeyan.cn/journals/subject/psychiatry/) · [EN](https://global.jikeyan.cn/en/journals/subject/psychiatry/) |
| 15 | Clinical Medicine | 临床医学 | 357 | 0 | [中文](https://jikeyan.cn/journals/subject/clinical-medicine/) · [EN](https://global.jikeyan.cn/en/journals/subject/clinical-medicine/) |
| 16 | Orthopedics | 骨科学 | 331 | 18 | [中文](https://jikeyan.cn/journals/subject/orthopedics/) · [EN](https://global.jikeyan.cn/en/journals/subject/orthopedics/) |
| 17 | Endocrinology | 内分泌学 | 316 | 1 | [中文](https://jikeyan.cn/journals/subject/endocrinology/) · [EN](https://global.jikeyan.cn/en/journals/subject/endocrinology/) |
| 18 | Rehabilitation | 康复医学 | 306 | 5 | [中文](https://jikeyan.cn/journals/subject/rehabilitation/) · [EN](https://global.jikeyan.cn/en/journals/subject/rehabilitation/) |
| 19 | Epidemiology | 流行病学 | 274 | 0 | [中文](https://jikeyan.cn/journals/subject/epidemiology/) · [EN](https://global.jikeyan.cn/en/journals/subject/epidemiology/) |
| 20 | Medical Informatics | 医学信息学 | 269 | 4 | [中文](https://jikeyan.cn/journals/subject/medical-informatics/) · [EN](https://global.jikeyan.cn/en/journals/subject/medical-informatics/) |
| 21 | Cardiology | 心脏病学 | 259 | 17 | [中文](https://jikeyan.cn/journals/subject/cardiology/) · [EN](https://global.jikeyan.cn/en/journals/subject/cardiology/) |
| 22 | Physiology | 生理学 | 254 | 11 | [中文](https://jikeyan.cn/journals/subject/physiology/) · [EN](https://global.jikeyan.cn/en/journals/subject/physiology/) |
| 23 | Radiology | 放射学 | 242 | 39 | [中文](https://jikeyan.cn/journals/subject/radiology/) · [EN](https://global.jikeyan.cn/en/journals/subject/radiology/) |
| 24 | Pulmonology | 呼吸病学 | 235 | 3 | [中文](https://jikeyan.cn/journals/subject/pulmonology/) · [EN](https://global.jikeyan.cn/en/journals/subject/pulmonology/) |
| 25 | Obstetrics and Gynecology | 妇产科学 | 188 | 10 | [中文](https://jikeyan.cn/journals/subject/obstetrics-gynecology/) · [EN](https://global.jikeyan.cn/en/journals/subject/obstetrics-gynecology/) |
| 26 | Critical Care | 重症医学 | 179 | 51 | [中文](https://jikeyan.cn/journals/subject/critical-care/) · [EN](https://global.jikeyan.cn/en/journals/subject/critical-care/) |
| 27 | Gastroenterology | 胃肠病学 | 173 | 9 | [中文](https://jikeyan.cn/journals/subject/gastroenterology/) · [EN](https://global.jikeyan.cn/en/journals/subject/gastroenterology/) |
| 28 | Anesthesiology | 麻醉学 | 169 | 27 | [中文](https://jikeyan.cn/journals/subject/anesthesiology/) · [EN](https://global.jikeyan.cn/en/journals/subject/anesthesiology/) |
| 29 | Pathology | 病理学 | 143 | 9 | [中文](https://jikeyan.cn/journals/subject/pathology/) · [EN](https://global.jikeyan.cn/en/journals/subject/pathology/) |
| 30 | Internal Medicine | 内科学 | 142 | 53 | [中文](https://jikeyan.cn/journals/subject/internal-medicine/) · [EN](https://global.jikeyan.cn/en/journals/subject/internal-medicine/) |
| 31 | Urology | 泌尿科学 | 133 | 7 | [中文](https://jikeyan.cn/journals/subject/urology/) · [EN](https://global.jikeyan.cn/en/journals/subject/urology/) |
| 32 | Nutrition | 营养学 | 131 | 50 | [中文](https://jikeyan.cn/journals/subject/nutrition/) · [EN](https://global.jikeyan.cn/en/journals/subject/nutrition/) |
| 33 | Ophthalmology | 眼科学 | 105 | 33 | [中文](https://jikeyan.cn/journals/subject/ophthalmology/) · [EN](https://global.jikeyan.cn/en/journals/subject/ophthalmology/) |
| 34 | Dermatology | 皮肤病学 | 103 | 26 | [中文](https://jikeyan.cn/journals/subject/dermatology/) · [EN](https://global.jikeyan.cn/en/journals/subject/dermatology/) |
| 35 | Otolaryngology | 耳鼻咽喉科学 | 97 | 3 | [中文](https://jikeyan.cn/journals/subject/otolaryngology/) · [EN](https://global.jikeyan.cn/en/journals/subject/otolaryngology/) |
| 36 | Geriatrics | 老年医学 | 96 | 4 | [中文](https://jikeyan.cn/journals/subject/geriatrics/) · [EN](https://global.jikeyan.cn/en/journals/subject/geriatrics/) |
| 37 | Biostatistics | 生物统计学 | 83 | 0 | [中文](https://jikeyan.cn/journals/subject/biostatistics/) · [EN](https://global.jikeyan.cn/en/journals/subject/biostatistics/) |
| 38 | Hematology | 血液学 | 71 | 0 | [中文](https://jikeyan.cn/journals/subject/hematology/) · [EN](https://global.jikeyan.cn/en/journals/subject/hematology/) |
| 39 | Emergency Medicine | 急诊医学 | 54 | 0 | [中文](https://jikeyan.cn/journals/subject/emergency-medicine/) · [EN](https://global.jikeyan.cn/en/journals/subject/emergency-medicine/) |
| 40 | Immunology | 免疫学 | 36 | 1 | [中文](https://jikeyan.cn/journals/subject/immunology/) · [EN](https://global.jikeyan.cn/en/journals/subject/immunology/) |
| 41 | Occupational Health | 职业卫生 | 24 | 0 | [中文](https://jikeyan.cn/journals/subject/occupational-health/) · [EN](https://global.jikeyan.cn/en/journals/subject/occupational-health/) |
| | **Total assignments** | **学科计次合计** | **16081** | **1935** | |
<!-- END SPECIALTIES TABLE -->

The same table is available as `data/specialties_41.csv` for programmatic use.

---

## No-APC journals: the practical first pass

`data/no_apc_biomedical_journals.csv` contains **1,582 journals** whose source record explicitly states that no article processing charge applies (`has_apc = false`). This is the subset clinicians most often ask for when they need a submission route without a mandatory fee.

Three important qualifications:

1. **Unknown is not free.** 2,413 journals have an unknown APC status (`has_apc = null`). They are deliberately excluded from the no-APC file; treating unknown as free would be inaccurate.
2. **APC status is a snapshot.** Publishers change fees. Always confirm on the journal's own fee page before submitting.
3. **No-APC does not mean no cost.** Other charges, currency conversion, or optional services may still apply.

```bash
python3 examples/query_journals.py --no-apc --specialty nursing --limit 10
```

```r
Rscript examples/query_journals.R --no-apc --specialty nursing --limit 10
```

---

## Python example

```python
import csv

with open("data/biomedical_oa_journals_7500.csv", encoding="utf-8", newline="") as fh:
    rows = [row for row in csv.DictReader(fh) if row["apc_status"] == "no_apc"]

for row in rows[:3]:
    print(row["title"], row["jikeyan_zh_url"], sep="\n  ")
```

### CLI reference

Both query scripts accept the same filters:

| Flag | Meaning |
|---|---|
| `--specialty` | Subject slug or English/Chinese label, e.g. `biostatistics`, `Oncology`, `医学` |
| `--no-apc` | Keep only explicit `apc_status = no_apc` |
| `--country` | ISO 3166-1 alpha-2 code, e.g. `GB`, `US`, `IN` |
| `--query` | Case-insensitive title substring |
| `--limit` | Maximum rows; `0` returns all matches |
| `--json` | Emit `{total_matches, returned, journals[]}` |

Example output:

```text
Matched 1582 journals; showing 1. Source: DOAJ + OpenAlex open metadata.

Ab Intus
  eISSN 2618-2734 | Universidad Nacional de Río Cuarto. Facultad de Agronomía y Veterinaria | AR
  Specialty: Medicine
  No APC (explicitly recorded) | Licence: CC BY-NC-SA | OpenAlex works: 143
  ZH: https://jikeyan.cn/journals/ab-intus/
  EN: https://global.jikeyan.cn/en/journals/ab-intus/
```

## R example

`examples/query_journals.R` is plain base R: `read.csv`, `grepl`, `strsplit`, no packages. It supports the same filters and prints the same authoritative links. Usage and matching rules are documented in the script header.

---

## MCP integration

The companion server exposes the same directory to any MCP client, offline and without an API key:

```bash
npx -y github:871922384/jikeyan-research-mcp
```

Claude Desktop / Cursor / Windsurf configuration:

```json
{
  "mcpServers": {
    "jikeyan-research-mcp": {
      "command": "npx",
      "args": ["-y", "github:871922384/jikeyan-research-mcp"]
    }
  }
}
```

Relevant tool: `search_oa_medical_journals`

```json
{
  "subject": "nursing",
  "no_apc_only": true,
  "limit": 5
}
```

The tool returns structured JSON plus a Markdown summary, including the same `https://jikeyan.cn/journals/<slug>/` and `https://global.jikeyan.cn/en/journals/<slug>/` detail links. Use this repository when you need the full table or a reproducible file; use the MCP server when an agent needs a live lookup.

---

## Data provenance and build

Frozen inputs:

- `data/source/oa-medical-journals-7500.json` — canonical 7,500-record snapshot, version 2.0.0, snapshot date **2026-12-11**, licence **CC-BY-4.0**, from the `jikeyan-research-mcp` dataset collection. It provides title, ISSN/eISSN, subject slugs, `has_apc`, and OpenAlex `works_count`.
- `data/source/catalog_enrichment.jsonl` — publisher, country, languages, licence string, DOAJ URL, and OpenAlex ID, joined on `slug` from the official public catalog at <https://jikeyan.cn/api/catalog/oa-journals.json>. The snapshot covers all 7,500 slugs and is checked field-by-field against the canonical snapshot during the build.

Upstream sources: **DOAJ** (<https://doaj.org/api/search/journals/>) for directory, ISSN, publisher, country, language, subject, licence and APC metadata; **OpenAlex** (<https://api.openalex.org/sources>) for ISSN-matched source identifiers and publication volume. Records are ISSN-deduplicated.

Rebuild everything offline:

```bash
python3 scripts/build_dataset.py
python3 scripts/build_dataset.py --update-readme   # refresh the 41-row table above
```

Refresh the enrichment snapshot (explicit network step):

```bash
python3 scripts/refresh_catalog_enrichment.py
```

The build fails rather than emitting a partial or inconsistent dataset: it checks 7,500 unique slugs, 41 subjects, subject totals, shared-field equality, empty titles, and enrichment coverage.

### URL verification

The subject route was verified against the live site on **2026-12-12**. The real format is:

- `https://jikeyan.cn/journals/subject/<slug>/`
- `https://global.jikeyan.cn/en/journals/subject/<slug>/`
- Journal detail pages: `https://jikeyan.cn/journals/<slug>/` and `https://global.jikeyan.cn/en/journals/<slug>/`

All 41 Chinese subject pages and all 41 English subject pages on the global mirror were checked on 2026-12-12 and returned HTTP 200. Journal detail pages use the same slug convention and were spot-checked across both hosts; a `/journals/specialty/<slug>/` path is **not** used anywhere in the data because it does not match the deployed routes.

---

## Scope and compliance boundaries

- **Metadata only.** This repository publishes directory facts: title, ISSN/eISSN, publisher, country, language, licence string, subject slugs, APC status, OpenAlex identifier, publication volume, and links.
- **No commercial metrics.** It contains no journal impact factor value, no Clarivate JCR quartile, no Journal Citation Reports ranking, no CiteScore, no 中科院分区, and no comparable commercial metric. Nothing here ranks or evaluates journal quality.
- **No paywall circumvention.** It provides no full text, no proxy access, no SCI-HUB route, and no mechanism to bypass a subscription or paywall.
- **No clinical use.** It is not a diagnostic tool, does not contain patient data or PHI, and must not be used to make diagnosis or treatment decisions.
- **No endorsement.** Inclusion does not imply endorsement by DOAJ, OpenAlex, any publisher, any indexing service, or the maintainers. Licence and APC values are recorded facts, not legal advice.
- **Verify before submitting.** Fees, licences, and indexing change. Confirm on the journal's official site.

---

## Citation

`CITATION.cff` is provided for GitHub's citation button. BibTeX:

```bibtex
@misc{jikeyan_open_biomedical_oa_2026,
  author       = {{JiYan Research}},
  title        = {Open Biomedical OA Journals: 7,500 DOAJ and OpenAlex Biomedical Open-Access Journals},
  year         = {2026},
  version      = {1.0.0},
  publisher    = {GitHub},
  howpublished = {\url{https://github.com/871922384/open-biomedical-oa-journals}},
  note         = {Dataset licensed CC-BY-4.0; code licensed MIT}
}
```

For the companion tools and datasets, see <https://github.com/871922384/jikeyan-research-mcp>.

---

## License

Dual licensing, clearly separated:

| Material | Licence |
|---|---|
| Source code (`scripts/`, `examples/`, `tests/`) | **MIT** |
| Data files (`data/**`, including CSV, JSONL, manifest and source snapshots) | **CC-BY-4.0** |
| Documentation (`README.md`, `DATASET_CARD.md`, `CITATION.cff`) | **CC-BY-4.0** |

See `LICENSE` for the full statement. When redistributing the data, attribute "JiYan Research, Open Biomedical OA Journals, CC-BY-4.0" and link to this repository.

## Contributing

Corrections are welcome through GitHub Issues: include the journal `slug`, the field, the current value, and a public source URL. Do not submit fee guesses, metric claims, or full-text files. Rebuild and run tests before proposing a data change:

```bash
python3 -m unittest discover -s tests -v
```
