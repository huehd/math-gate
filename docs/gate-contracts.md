# Gate Contracts — math-gate

A gate is NOT a stage. A stage is "where I am"; a gate is "what I must satisfy to leave."

Every gate has three components:
- **enter_condition** — what must exist before this gate can be evaluated
- **pass_criteria** — what must be true for the gate to pass (varies by mode)
- **fail_fallback** — what to do when the gate fails (never "just continue")

The `workflow-orchestrator` evaluates each gate. No other skill may self-certify gate passage.

---

## G1: PROBLEM_PARSED

**Purpose**: The problem is understood, classified, and decomposed into subquestions. Before this gate passes, no method selection should begin.

### enter_condition
- `problem_files/` is non-empty and `preflight_report.json` reports PASS
- User has confirmed the problem statement is accessible

### pass_criteria

| Mode | Criteria |
|------|----------|
| Light | `planning/problem_parse.md` exists and is non-empty |
| Standard | Above + `planning/problem_classification.json` exists |
| Strict | Above + `planning/symbol_table.md` + `planning/model_assumptions.md` exist |

### fail_fallback
- If `problem_files/` is empty → block, ask user to add files
- If parse is incomplete → re-run `problem-analyzer` with specific gaps
- If classification is wrong → re-classify, do not proceed to method selection

### responsible skill
`problem-analyzer`

---

## G2: METHOD_VALIDATED ★

**Purpose**: Every candidate method has been tested against real data (or at minimum, mathematically justified) before any production code is written. This is the most common point of failure in real contests — a method that looks elegant in discussion but fails on actual data.

### enter_condition
- G1 pass
- Per-Qx: `planning/problem_parse.md` clearly identifies the subquestion

### pass_criteria

| Mode | Criteria |
|------|----------|
| Light | `methods/Qx/qx_method_candidates.md` exists with ≥1 candidate. PoC optional. |
| Standard | ≥2 candidates per Qx. Primary candidate has ≤30-line PoC script under `methods/Qx/poc/` that outputs a feasibility number on actual (or representative) data. |
| Strict | ≥2 candidates per Qx. EVERY candidate has ≤30-line PoC + feasibility number. Baseline method explicitly identified. |

**PoC Definition**: A Proof-of-Concept is a ≤30-line script that applies the candidate method to a small slice of the actual data (or synthetic data matching its structure) and outputs one feasibility metric (e.g., convergence status, fit quality, runtime on representative size). The PoC proves the method CAN run on this data before full implementation.

**A candidate without a PoC (Standard/Strict) is NOT validated and cannot proceed to code generation.**

### fail_fallback
- If no candidate has a working PoC → mark all as `[NEEDS_POC]`, do not enter G3
- If all PoCs fail → escalate: "No method passed PoC on this data. We need to reconsider the problem framing or data quality."
- If only one candidate passes → that becomes the method; flag the gap in iteration log

### responsible skill
`method-engineer`

---

## G3: CODE_REVIEWED

**Purpose**: Generated code has been independently reviewed and the review is documented on disk. "Looks fine" is not a review.

### enter_condition
- G2 pass for the Qx
- Code exists at `code/Qx/*.py` (or `code/matlab/Qx/*.m`)

### pass_criteria

| Mode | Criteria |
|------|----------|
| Light | `results/Qx/experiments/round1/run_summary.json` shows exit code 0 |
| Standard | `code/Qx/reviews/qx_review.md` exists with ≥3 explicit pass items, each citing file:line |
| Strict | Above + ≥5 pass items + a table listing every inequality constraint with direction check |

**Review file format**: Each pass item must be:
```markdown
- [x] **<check description>** — verified at `code/Qx/qx_model.py:142`
```
Vague items like "code looks correct" do not count.

### fail_fallback
- If review file is missing → run `code-reviewer`, do not proceed to G4
- If < required pass items → reviewer must add specific checks
- If a pass item is generic/uncited → reject the review item, ask for file:line

### responsible skill
`code-reviewer`

---

## G4: RESULTS_FROZEN ★

**Purpose**: Numerical results are captured in an immutable snapshot before the paper references them. This prevents the "fixed a bug at 3am, paper still has old numbers" failure mode.

### enter_condition
- G3 pass for the Qx

### pass_criteria

| Mode | Criteria |
|------|----------|
| Light | `results/Qx/qx_results.json` or `results/Qx/qx_results.csv` exists |
| Standard | `results/Qx/frozen_numbers.json` exists AND its `frozen_at` timestamp is newer than every `code/Qx/*` source file |
| Strict | Above + `robustness/Qx/qx_robustness_report.md` exists with ≥5 explicit checked items |

**frozen_numbers.json format**:
```json
{
  "Q1": {
    "optimal_cost": {
      "value": 42300,
      "source_artifact": "results/Q1/experiments/round3/metrics/metrics.json",
      "source_kind": "metrics_json",
      "artifact_sha256": "2d711642b726b04401627ca9fbac32f5da7e5f3f5a1322f1f7f4a57f2dbbf4f6",
      "run_summary": "results/Q1/experiments/round3/run_summary.json",
      "producing_script": "code/Q1/q1_model.py",
      "source_file": "code/Q1/q1_model.py",
      "source_line": 95,
      "experiment_round": 3,
      "frozen_at": "2026-03-15T14:30:00Z",
      "frozen_by_skill": "result-builder"
    }
  },
  "frozen_at": "2026-03-15T14:30:00Z"
}
```

### fail_fallback
- If frozen_numbers is stale → block, require re-freeze with change log
- If robustness report is missing (Strict) → run robustness-checker
- If results don't match code output → re-run code, re-freeze

### responsible skill
`result-builder`

---

## G5: PAPER_SECTION_READY

**Purpose**: The paper section for Qx meets minimum quality criteria before final assembly.

### enter_condition
- G4 pass for the Qx
- `methods/Qx/qx_final_method.md` exists (Rule 1)
- `results/Qx/qx_final_result_analysis.md` exists (Rule 2)
- `results/Qx/qx_solution_package.md` exists (Rule 3)

### pass_criteria

| Mode | Criteria |
|------|----------|
| Light | `paper/sections/qx.md` exists and is non-empty |
| Standard | Section ≥800 words; every figure and table mentioned is cited with `[Fig X]` or `[Table Y]` |
| Strict | Above + every numerical result has ≥3 discussion dimensions: sensitivity analysis / physical meaning interpretation / baseline comparison / cross-subquestion consistency / uncertainty quantification |

### fail_fallback
- If section is too short → expand, specify which sub-sections need more content
- If figures/tables are uncited → add citations
- If numerical results lack discussion → add analysis dimensions

### responsible skill
`paper-writer`

---

## G6: AUDIT_LAYER_PASSED

**Purpose**: Independent verification that the paper is correct, complete, and not fabricated. No single skill can self-certify — two orthogonal auditors must independently pass.

### enter_condition
- G5 pass for ALL subquestions
- `paper/final_paper_source.md` exists
- `paper/final_paper.docx` exists (or `paper/final_paper.tex` for LaTeX)

### pass_criteria

| Mode | Criteria |
|------|----------|
| Light | `paper/final_qa_report.md` exists with ≥1 auditor "PASS" |
| Standard | `paper/audits/consistency_audit.md` explicitly states "PASS" AND `paper/final_qa_report.md` explicitly states "PASS" |
| Strict | Above + every sub-check in `final_qa_report.md` must be explicitly `✅` |

### The Two Auditors

**1. consistency-auditor** → `paper/audits/consistency_audit.md`

Checks:
- Every numerical value in the paper matches `frozen_numbers.json`
- Every file path mentioned in the paper exists on disk
- Every symbol in the paper matches `planning/symbol_table.md`
- Every figure referenced has a corresponding file in `paper/figures/`
- Frozen snapshots are not stale (code mtime < frozen_at)

**2. quality-gatekeeper** → `paper/final_qa_report.md`

Three sub-checks:
- **(a) Evidence Gate**: Every numerical claim in the paper has a traceable source (code → frozen_numbers → paper)
- **(b) Completeness**: Every required artifact exists on disk (method docs, code, reviews, results, frozen numbers, figures, robustness)
- **(c) Anti-Fabrication**: No invented references, no numbers without code provenance, no claims unsupported by data

### fail_fallback
- If consistency-auditor fails → identify specific mismatches, fix in source, re-run auditor
- If evidence gate fails → identify which claims lack evidence, either produce evidence or remove claim
- If completeness fails → identify missing artifacts, generate them
- If anti-fabrication check flags something → remove fabricated content, state limitations honestly
- **Any single auditor failure blocks final assembly.**

### responsible skills
`consistency-auditor`, `quality-gatekeeper`

---

## Gate Transition Diagram

```
                    ┌──────────────────────────────────────────┐
                    │          workflow-orchestrator           │
                    │  (evaluates gates, routes skills)        │
                    └──────────────────────────────────────────┘
                                         │
            ┌────────────────────────────┼────────────────────────────┐
            ▼                            ▼                            ▼
     ┌─────────────┐            ┌─────────────┐            ┌─────────────┐
     │ problem-     │            │ mode         │            │ preflight    │
     │ analyzer     │───────────▶│ selection    │            │ check        │
     │  (G1)       │            │ Light/Std/   │            │ (startup)    │
     └─────────────┘            │ Strict       │            └─────────────┘
                                └──────┬──────┘
                                       │
              ┌────────────────────────┼────────────────────────┐
              ▼                        ▼                        ▼
       ┌─────────────┐         ┌─────────────┐         ┌─────────────┐
       │ method-      │         │ data-        │         │ algorithm-   │
       │ engineer     │         │ engineer     │         │ reference    │
       │  (G2) ★      │         │              │         │ (auxiliary)  │
       └──────┬──────┘         └──────────────┘         └─────────────┘
              │
    ┌─────────┴─────────┐
    ▼                   ▼
┌─────────┐      ┌─────────────┐
│ code-    │      │ code-        │
│ generator│─────▶│ reviewer     │
│          │      │  (G3)        │
└─────────┘      └──────┬──────┘
                        │
                ┌───────┴───────┐
                ▼               ▼
         ┌──────────┐   ┌──────────────┐
         │ result-   │   │ robustness   │
         │ builder   │   │ checker      │
         │  (G4) ★   │   │ (Strict)     │
         └─────┬─────┘   └──────────────┘
               │
    ┌──────────┼──────────┐
    ▼          ▼          ▼
┌────────┐ ┌────────┐ ┌────────────┐
│figure-  │ │paper-   │ │paper-       │
│engineer │ │writer   │ │formatter    │
│         │ │ (G5)    │ │             │
└────────┘ └────┬────┘ └────────────┘
                │
         ┌──────┴──────┐
         ▼              ▼
   ┌───────────┐  ┌──────────────┐
   │consistency│  │quality-       │
   │auditor    │  │gatekeeper     │
   │ (G6 L1)   │  │ (G6 L2)       │
   └─────┬─────┘  └──────┬───────┘
         │               │
         └───────┬───────┘
                 ▼
          ┌────────────┐
          │  FINAL     │
          │  DELIVERY  │
          └────────────┘
```

## Light Mode Fast Path

In Light Mode, the orchestrator can skip some sequential dependencies:

```
G1 → G2 (no PoC) → G4 (plain results) → G5 (basic paper) → G6 (single audit)
```

Data engineering is done inline by code-generator. Code review is replaced by run-check. Robustness is skipped. But every gate still fires — just with relaxed criteria.

## Mode Transition

If the orchestrator discovers mid-pipeline that a problem is harder than initially classified:
- It can upgrade mode (Light → Standard, Standard → Strict)
- All downstream artifacts are marked DIRTY
- Gates already passed at lower criteria must be re-evaluated at new criteria

If the user requests a downgrade against recommendation:
- Orchestrator must warn once with specific reasons
- After user confirmation, proceed with downgrade
- Log the downgrade in `planning/progress_dashboard.md`
