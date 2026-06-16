---
name: code-generator
description: Use when methods are validated (G2 passed) and you need to generate Python or MATLAB model code. Code must output to results/Qx/experiments/roundN/ structure, use SEED=2026, and save all results to files.
---

# Code Generator

Generate model code from validated method plans. Confirm language before writing.

<HARD-GATE>
Do NOT generate code before method-engineer has produced `methods/Qx/qx_final_method.md` or at minimum `qx_method_candidates.md` with [CHOSEN] method. Code without a method plan is guesswork.
</HARD-GATE>

## Language Rule

Default: Python. Ask once if unclear. If `code/matlab/` exists, continue with MATLAB.

## Output Structure

```
code/Qx/
├── qx_model.py          # Main implementation
├── qx_visualization.py  # Optional
├── README.md
└── reviews/             # Populated by code-reviewer
```

## Code Requirements

- `SEED = 2026` — fixed, reproducible
- All outputs to files (CSV, JSON, PNG) — never console-only
- Output to `results/Qx/experiments/roundN/{figures,tables,metrics,logs}/`
- Generate `run_summary.json`: `{exit_code, runtime_sec, input_files, output_files, seed}`
- Code structure mirrors `qx_final_method.md` algorithm steps
- No interactive input (no `input()`, no `addpath()` dynamically)

## MATLAB Constraints

- No Live Scripts, no App Designer
- `rng(2026)` at top
- Function-based, script entry point
