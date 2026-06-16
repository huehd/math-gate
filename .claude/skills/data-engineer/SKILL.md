---
name: data-engineer
description: Use when problem_files/ contains raw data attachments and you need to audit, clean, and plan data usage before modeling. Must run before code-generator uses the data.
---

# Data Engineer

Audit raw data, produce cleaned copies, and create a data plan. Never touch original files.

<HARD-GATE>
Do NOT clean data in `workspace/data_raw/`. All cleaning outputs go to `workspace/data_clean/`. Read `input_manifest.json` to confirm attachment roles — do not guess from filenames.
</HARD-GATE>

## Output

- `workspace/data_clean/*.csv` — cleaned data
- `workspace/data_clean/data_report.md` — audit findings
- `planning/data_plan.json` — per-subquestion data mapping

## Audit Checklist

For each raw_data file: rows, columns, dtypes, missing % per column, outlier count (3σ/IQR), duplicate rows, time-series continuity.

## Cleaning Rules

| Issue | Action |
|-------|--------|
| Missing <5% | Linear interpolation (time-series) / median fill |
| Missing 5–20% | Multiple imputation or flag as missing category |
| Missing >20% | Report to modeler — may drop column |
| Outliers | Flag, don't delete |
| Unit mismatch | Standardize, log conversion |

## Attachment Role Detection

`preflight_check.py` auto-classifies. Watch for: files with "result"/"template"/"答案" in name → result_template → do NOT clean as raw data. Confirm roles before proceeding.

## Red Flags

- Modifying files in `workspace/data_raw/`
- Cleaning a result template as if it were raw data
- Guessing column meanings without checking `input_manifest.json`
