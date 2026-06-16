---
name: code-reviewer
description: Use when model code has been generated and must be reviewed before running experiments. Reviews must write a file to disk with file:line citations — verbal "looks good" does not count.
---

# Code Reviewer

<HARD-GATE>
Do NOT invoke result-builder or run experiments until `code/Qx/reviews/qx_review.md` exists on disk with the required number of file:line-cited pass items. Verbal approval is not a review.
</HARD-GATE>

## Iron Law

```
NO EXPERIMENTS WITHOUT A WRITTEN REVIEW ON DISK
```

## Pass Item Requirements

| Mode | Minimum pass items | Extra |
|------|-------------------|-------|
| Light | Code runs (verified by `run_summary.json`) | — |
| Standard | ≥3, each citing `file:line` | — |
| Strict | ≥5, each citing `file:line` | + inequality constraint direction table |

## Required Checks (pick from)

1. Data loading correctness — right file, right columns
2. Model matches `qx_final_method.md`
3. Numerical stability — no div/0, NaN propagation
4. Results completeness — all required outputs saved
5. SEED fixed — `SEED = 2026` set
6. Boundary handling — empty data, single row, extremes
7. Performance — obvious O(n²)→O(n) opportunities
8. Dependencies — imports complete, no missing packages

## Review Format

```markdown
- [x] **Data loading** — correct CSV and columns. `code/Q1/q1_model.py:24-28`
- [x] **Model matches plan** — equation matches §4.1. `code/Q1/q1_model.py:45-62`
- [x] **SEED fixed** — line 12. `code/Q1/q1_model.py:12`
```

Vague items ("code looks correct") do NOT count.

## Rationalization Table

| Excuse | Reality |
|--------|---------|
| "Code is simple, no review needed" | Simple code has bugs. Review takes 5 minutes. |
| "I'll review after running" | Running unreviewed code on wrong data wastes hours. |
| "I reviewed it mentally" | Mental review = no artifact = gate fails. |
| "Just this once" | Every "once" becomes the pattern. |

## Red Flags

- Review file missing from disk
- Pass items without `file:line`
- "Looks good" as a pass item
- < required number of pass items

**All of these mean: Write the review file properly.**
