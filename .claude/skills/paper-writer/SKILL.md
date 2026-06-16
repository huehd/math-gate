---
name: paper-writer
description: Use when results are frozen and solution packages exist for all subquestions — before formatting the final .docx. Writes paper sections from solution packages and frozen numbers only. Never invents data or references.
---

# Paper Writer

Write paper sections from solution packages. Every numerical claim must trace to `frozen_numbers.json`.

<HARD-GATE>
Do NOT invoke paper-formatter or write any numerical claim until:
1. `results/Qx/reports/qx_solution_package.md` exists per Qx (Rule 3)
2. `results/Qx/frozen_numbers.json` exists per Qx (Rule 2, Standard/Strict)
3. `methods/Qx/qx_final_method.md` exists per Qx (Rule 1)
</HARD-GATE>

## Iron Law

```
NO PAPER TEXT WITHOUT A SOLUTION PACKAGE AND FROZEN NUMBERS
```

## Input Priority

1. `qx_solution_package.md` — **primary source**
2. `frozen_numbers.json` — number authority
3. `qx_final_method.md` — method description
4. Never: raw `results/Qx/experiments/` output

## Strict Mode: Discussion Rule

Every numerical result must discuss ≥3 dimensions: physical meaning, sensitivity, baseline comparison, cross-Qx consistency, uncertainty.

## Anti-Fabrication

- Every reference must have a verifiable source (DOI/URL or file in `workspace/papers/`)
- Every number must exist in `frozen_numbers.json`
- If a number is missing, flag it — don't invent

## Rationalization Table

| Excuse | Reality |
|--------|---------|
| "I'll add the reference later" | Later never comes. Add it now. |
| "This number is approximately right" | Approximate ≠ frozen. Use the frozen value. |
| "One unsourced claim won't matter" | The auditor will catch it. Gate G6 will fail. |
| "I'll source numbers after writing" | Writing without sources creates fabricated claims. |

## Red Flags

- Numerical claim without frozen_numbers provenance
- "According to literature..." without a specific citation
- Discussion <3 dimensions per number (Strict)
- Solution package missing for a Qx being written

**All of these mean: Stop. Fix the evidence chain.**
