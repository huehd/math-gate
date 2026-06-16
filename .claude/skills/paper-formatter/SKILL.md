---
name: paper-formatter
description: Use when paper source (final_paper_source.md) is complete and you need to generate a formatted .docx with format gate checks — word count, heading hierarchy, figure/table citations.
---

# Paper Formatter

Generate .docx and run format gate. Do NOT call the output "final" until both evidence gate AND format gate pass.

<HARD-GATE>
Do NOT mark final_paper.docx as deliverable until `check_paper_format.py` passes: word count met, heading levels correct (1/1.1/1.1.1), all figures and tables cited.
</HARD-GATE>

## Format Requirements

| Mode | Word count | Heading structure | Figure/table citation |
|------|-----------|-------------------|----------------------|
| Light | ≥5000 | — | — |
| Standard | ≥8000 | 1/1.1/1.1.1 | All cited |
| Strict | ≥18000 | 1/1.1/1.1.1 | All cited |

## Delivery Gate

Only call `final_paper.docx` the final deliverable when BOTH pass:
- Evidence gate (`paper/audits/evidence_gate_report.json` → PASS)
- Format gate (`paper/format_check_report.json` → PASS)

## Contest Rules Auto-Detection

If `problem_files/` contains a rules/instructions file (named with "rules", "instructions", "guidelines", "参赛须知", or similar keywords), extract format requirements and add to check list.
