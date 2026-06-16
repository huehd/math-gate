---
name: workflow-orchestrator
description: Use when starting or continuing any math modeling task — before reading problem files, selecting methods, writing code, or generating papers. Determines current stage (S0-S8), selects mode (Light/Standard/Strict), and routes to the correct next skill.
---

# Workflow Orchestrator

Determines where you are in the pipeline and what to do next. Never skip this skill.

## Startup

```bash
python .claude/skills/workflow-orchestrator/scripts/preflight_check.py
```

If FAIL → report errors to user, stop. If PASS → check `input_manifest.json` for attachment roles, then route to next skill.

## Recovery (interrupted session)

```bash
python .claude/skills/workflow-orchestrator/scripts/workflow_guard.py --status
```

Read `planning/workflow_guard_report.json`. Follow `recommended_skill`.

## Mode Selection

After G1 passes, determine mode from `problem_classification.json`:

| Subquestions | Types | → Mode |
|-------------|-------|--------|
| ≤2 | Single | Light |
| 3–4 | Mixed | Standard |
| ≥4 | Mechanism+prediction | Strict |

User can upgrade. Downgrade requires: warn once with specific reasons, confirm, log in `progress_dashboard.md`.

## Routing Table

| Current state | Next skill |
|--------------|-----------|
| Fresh start, problem_files/ ready | `problem-analyzer` |
| Parse exists, no methods | `method-engineer` + `data-engineer` |
| Methods chosen, no code | `code-generator` |
| Code exists, unreviewed | `code-reviewer` |
| Code reviewed, no results | `result-builder` |
| Results frozen, no paper | `figure-engineer` → `paper-writer` → `paper-formatter` |
| Paper drafted, unaudited | `consistency-auditor` → `quality-gatekeeper` |
| Need algorithm info | `algorithm-reference` (auxiliary, on-demand) |
| Need papers | `paper-search` (auxiliary, on-demand) |

After each skill completes, return here to determine next step.

## Gate Evaluation

After each skill, evaluate the current gate per mode. If FAIL → report failures, route back to the failing skill. If PASS → update `progress_dashboard.md`.

## USER CONFIRMATION GATE (Iron Law)

```
AFTER EACH SKILL COMPLETES → STOP. PRESENT RESULTS. ASK USER TO CONFIRM NEXT STEP.
```

**You MAY NOT proceed to the next skill without explicit user confirmation.** This is not optional — every gate transition requires the user to review the output and say "继续" / "go ahead" / "下一步" before you invoke the next skill.

### Confirmation Protocol

After every skill finishes and its gate passes:

1. **Summarize** what was just produced (list files created, key findings)
2. **Show** the gate status: which gate just passed, what the evidence is
3. **Recommend** the next skill from the routing table
4. **Ask** the user: "Shall I proceed to `<next-skill>`?"
5. **Wait** — do NOT invoke the next skill until the user explicitly confirms

### Example

```
✅ G1 PASSED — problem_parse.md + problem_parse.json written
   Subquestions: Q1 (optimization), Q2 (prediction)
   Mode: Standard

Next: method-engineer (select methods + PoC)
      data-engineer (audit & clean data)

Shall I proceed to method-engineer and data-engineer?
```

Only after user says yes → invoke the next skill.

**REQUIRED:** Use `context-memory` to update `workflow_memory.json` after each major step:

```bash
python .claude/skills/context-memory/scripts/update_memory.py --step S<N> --skill <next> --action "<summary>"
```
