# problem_files/ — Problem & Attachments

This is the **single user-input entry point** for math-gate. The workflow starts here — `preflight_check.py` inspects this directory before any pipeline step runs.

## Directory Structure

```
problem_files/
├── problem.pdf                 # Problem statement (PDF, .docx, .txt, or .md)
├── guidelines.pdf              # Optional: contest formatting rules
├── attachment_1_data.csv       # Supplementary data (raw)
├── attachment_2_data.xlsx      # Supplementary data (raw)
├── result_template.xlsx        # If required: submission template
└── README.md                   # This file
```

## Usage

1. Place the problem statement (PDF/Word/text) directly in this directory — supports `.pdf` `.docx` `.txt` `.md`
2. Place all official supplementary data here — supports `.csv` `.xlsx` `.json` `.mat`
3. If there's a result submission template, put it here too — the system auto-detects and does **not** treat it as raw data for cleaning
4. Tell your agent: **"Start generating the math modeling paper"**

## Attachment Role Auto-Detection

`preflight_check.py` auto-classifies files by name:

| Filename pattern | Auto-detected role | Treatment |
|------------------|-------------------|-----------|
| Contains `result` / `template` / `answer` / `submission` | Result template | **Excluded** from data cleaning; format-only reference |
| `.pdf` `.docx` `.txt` `.md` | Problem statement | Used for reading and parsing |
| `.csv` `.xlsx` `.json` `.mat` | Raw data | Cleaned before modeling |

Results are written to `planning/input_manifest.json`. If auto-detection is wrong, manually edit that file to correct roles.

## Key Rules

- **Raw data in this directory is never modified** — cleaned copies go to `workspace/data_clean/`
- Don't let result templates get cleaned as raw data — the system auto-detects them
- If the problem is a scanned/image PDF, manual text extraction or OCR may be needed
- This directory is excluded from git by default (contest problem files are usually copyrighted)
