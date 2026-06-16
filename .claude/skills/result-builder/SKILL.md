---
name: result-builder
description: Use when code is reviewed (G3 passed) and you need to run experiments, analyze results, freeze numbers, and prepare the solution package for the paper writer. Generates the immutable frozen_numbers.json snapshot.
---

# Result Builder

Run experiments, freeze numbers, prepare paper materials.

<HARD-GATE>
Do NOT invoke paper-writer or let any numerical claim enter the paper until `frozen_numbers.json` exists for every Qx (Standard/Strict). Numbers in the paper that aren't in the freeze are fabricated.
</HARD-GATE>

## Iron Law

```
NO PAPER NUMBERS WITHOUT A FROZEN SNAPSHOT FIRST (Standard/Strict)
```

## Freeze Convention

Numbers flow: `code → results → frozen_numbers.json → paper`. The freeze is immutable.

To change a frozen number: **unfreeze (log reason) → modify (code) → re-freeze (regenerate JSON).** Never hand-edit `frozen_numbers.json`.

## Per-Mode Output

| Mode | Output |
|------|--------|
| Light | `results/Qx/qx_results.json` or `.csv` |
| Standard | `frozen_numbers.json` (newer than all code/Qx/* source files) |
| Strict | Above + `robustness/Qx/qx_robustness_report.md` (≥5 checked items) |

## Solution Package

`results/Qx/reports/qx_solution_package.md` is the paper-writer's primary input. Contains: key numbers, figure references, conclusions, discussion dimensions.

## Freeze Command

```bash
python .claude/skills/result-builder/scripts/freeze_numbers.py --qx Q1 --round 3
```

If re-freezing: `--reason "Bug fix: column index changed from 3 to 4"`

## Rationalization Table

| Excuse | Reality |
|--------|---------|
| "I'll freeze after the paper is written" | Numbers will drift. Freeze first. |
| "Just one number, I'll remember it" | You won't. The auditor will catch it. |
| "Re-freezing is tedious" | Less tedious than explaining wrong numbers to judges. |
| "I'll edit frozen_numbers.json directly" | Iron law violation. Freeze is immutable. |

## Red Flags

- Paper references a number not in `frozen_numbers.json`
- `frozen_numbers.json` hand-edited
- Freeze stale (code mtime > frozen_at)
- No solution package before paper-writer
- `[REJECTED]` methods still in code/Qx/

**All of these mean: Stop. Fix the freeze chain.**
