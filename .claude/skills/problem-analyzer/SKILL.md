---
name: problem-analyzer
description: Use when starting a new contest problem — after orchestrator routing, before any method selection. You have a problem PDF/Word in problem_files/ and need to extract subquestions, classify problem types, build a symbol table, and identify assumptions.
---

# Problem Analyzer

Decompose the problem into structured subquestions. Do NOT select methods yet.

<HARD-GATE>
Do NOT invoke method-engineer, propose any model, or write any code until parse + classification files exist on disk. Verbal "I understand the problem" does not count.
</HARD-GATE>

## Output (per mode)

| Mode | Must produce |
|------|-------------|
| Light | `planning/problem_parse.md` + `planning/problem_parse.json` |
| Standard | Above + `planning/problem_classification.json` |
| Strict | Above + `planning/symbol_table.md` + `planning/model_assumptions.md` |

## Problem Parse Structure

```markdown
# Problem Parse — <title>

## Goals
## Objects
## Constraints
## Available Data (table: file, content, format)
## Subquestions

### Q1: <title>
- Task: <concrete description>
- Input: <data needed>
- Output: <expected result>
- Type guess: <optimization|prediction|evaluation|mechanism|classification|graph|simulation|hybrid>
```

## Type Tags

`optimization` | `prediction` | `evaluation` | `mechanism` | `classification` | `graph_network` | `simulation` | `hybrid`

## Assumptions (Strict)

Separate necessary assumptions (model doesn't work without them) from simplifying ones (makes math easier). For each: state what happens if violated.

```
NECESSARY: Degradation is monotonic. If violated → RUL underestimated.
SIMPLIFYING: Temperature ignored. If violated → degradation rate may shift ±15%.
```
