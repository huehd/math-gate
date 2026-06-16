# math-gate — Project Conventions

Superpowers skills override defaults. User instructions take precedence.

## Start Rule

Any math modeling task: invoke `using-math-gate` first. It routes to `workflow-orchestrator`.

## Project Structure

```
your-contest-project/
├── problem_files/          # ← YOU put contest PDF + attachments here
├── planning/               # Auto-generated: parse, classification, memory
├── methods/Qx/             # Auto-generated: candidates, PoC, final method
├── code/Qx/                # Auto-generated: model code + reviews
├── results/Qx/             # Auto-generated: experiments + frozen_numbers.json
├── robustness/Qx/          # Auto-generated: sensitivity (Strict mode)
├── paper/                  # Auto-generated: sections, figures, audits, final .docx
├── workspace/
│   ├── data_raw/           # READ-ONLY — put raw data copies here
│   ├── data_clean/         # Auto-generated: cleaned data
│   ├── archived/           # Auto-generated: [REJECTED] methods
│   └── papers/             # Put reference PDFs here
└── scratch/                # Temporary, not reproducible
```

## Hard Conventions

- `workspace/data_raw/` is read-only. Never modify.
- `frozen_numbers.json` is never hand-edited. Unfreeze → modify → re-freeze.
- `[REJECTED]` methods auto-archive to `workspace/archived/`.
- All generated code uses `SEED = 2026`.
- Current-contest code lives in `code/Qx/`, never in skill directories.
- **User-confirmation gate**: After each skill completes and its gate passes, STOP and ask the user to confirm before proceeding to the next skill. No two skills may run back-to-back without explicit user approval between them.

## Figure Types

Type 1 诊断图 (internal) | Type 2 对比图 (maybe paper) | Type 3 论文图 (must pass render_check) | Type 4 附录图 (appendix)

## Mode System

Light (≤2 subquestions, single type) → Standard (3–4, mixed) → Strict (≥4, mechanism+prediction).
Orchestrator auto-selects. User can upgrade. Downgrade requires warning + confirmation.
