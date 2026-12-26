# hse-riddor-fatal-burden-mismatch

Fatal versus non-fatal reported injury burden mismatch across SIC 2007 sections and accident mechanisms in Great Britain, based on the HSE RIDDOR RIDKIND and RIDIND published tables (2014/15 to 2024/25).

- Author: Chengxuan Wang, School of Safety Engineering, China University of Mining and Technology, Xuzhou 221116, Jiangsu, China (ORCID 0009-0002-9609-2968).
- Target journal: Safety and Environmental Engineering (安全与环境工程).
- Status: submission package v3 complete. Quality gates: paper_quality_gate 100/100; gate B multi-vendor adversarial review v1 (DeepSeek, Zhipu GLM, Kimi) addressed through v2, v2 re-review by three vendors (DeepSeek, Qwen2.5-72B, Kimi-K2.6) cleared all P0 issues, v3 addressed nine merged P1 items and two P2 items; single-column Word/PDF submission layout (12 pages, anonymized); gate A page-by-page review PASS; gate C mechanical check FAIL 0 / WARN 0.

## Repository contents

| Path | Content |
|---|---|
| `manuscript/` | Chinese submission manuscript v3 in Markdown (anonymized for double-blind review), its single-column Word/PDF submission layout (12 pages, anonymized), and STROBE checklist v2 |
| `supplementary/` | Supplementary tables S1 to S4: annual summary 2014/15 to 2025/26, industry-by-mechanism cross cells (224 cells) and merged display (35 rows) with source CSVs, and full sensitivity results |
| `figures/` | Main figures 1 to 3 (PNG, 600 dpi) with source CSVs, bilingual captions, source manifest and figure verification JSON |
| `data/` | Derived aggregate tables from the public HSE RIDKIND and RIDIND tables: year-by-section-by-mechanism panel, pooled cross-cell table, merged display table, year totals, RIDIND section rates, `results_stage2.json`, analysis plan, data dictionary, results summary and Stage 1 check JSON |
| `scripts/` | Stage 1 check and brief verification, Stage 2 panel build and analysis and verification, figure scripts, manuscript v1 to v3 build and number traceability scripts, supplementary table build and verification, STROBE checklist build, gate B prompt builders and vendor runner, self-citation DOI check, gate scripts for v3 and layout and gate C record, single-column Word layout and PDF conversion, layout verification and measurement, in-flight lock check |
| `docs/` | Feasibility and novelty brief, innovation assessment, journal selection and scope alignment, journal self-citation verification, number traceability records v1 and v2, adversarial review records v1 and v2, author information pages, v3 revision and layout verification records, gate A page-by-page record, gate C mechanical check record, editorial office reply on figure format and fees, machine-readable audit and verification JSON files, and `Quality_gate_report.md` |

Print-ready 600 dpi TIFF copies of the figures are kept in the submission package and omitted here to keep the repository small. The PNG files carry the same 600 dpi content.

## Data sources

- HSE RIDKIND: https://www.hse.gov.uk/statistics/assets/docs/ridkind.xlsx
- HSE RIDIND: https://www.hse.gov.uk/statistics/assets/docs/ridind.xlsx
- Eurostat LFS hsw_ac1 (external magnitude comparison only): https://ec.europa.eu/eurostat/databrowser/view/hsw_ac1/default/table

Only published aggregate statistics are used. The downloaded source workbooks are not redistributed here; all files under `data/` are derived aggregate tables and results computed from the public tables. No individual-level data are included.

## Key data rules

- Main analysis window: 2014/15 to 2024/25 for RIDKIND, with 2025/26 available for the annual summary supplement.
- The two published tables use different reporting bases: RIDKIND covers fatal injuries to employees and the self-employed and non-fatal injuries to employees; RIDIND covers fatal injuries to employees and non-fatal injuries to employees. Comparisons across tables are restricted to the shared employee basis or explicitly labelled as magnitude reference only.
- Cross-cell suppression rule: of the 224 industry-by-mechanism cells, only the 21 cells with at least 10 fatal and at least 1,000 non-fatal cases are reported; the thresholds were pre-locked in the analysis plan, not chosen after inspecting the results.
- Cross-cell shares use fatal divided by fatal plus non-fatal (F/(F+N)) consistently throughout text, tables and supplementary tables.
- The shift-share decomposition is an arithmetic decomposition, not a causal or behavioural effect estimate.
- Mechanism-level Wilson intervals are wide for small counts and are not used as a formal ranking test.

## Reproducibility note

The scripts were run in the author's local pipeline. They use absolute paths rooted at the local project directory and read inputs from the Stage 1 and Stage 2 directories; corresponding files are collected here under `data/`, `figures/` and `manuscript/`. The reported tables, figures and numbers match `data/results_stage2.json` and `data/ridkind_panel_year_section_kind.csv`, as documented in `docs/Numbers_traceability_v2.md` and `docs/audit_numbers_v3.json`.
