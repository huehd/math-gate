# Output Layout — math-gate

## Design Principle

Every artifact has exactly ONE canonical location. No skill writes to another skill's territory. No file appears in two places unless it's a deliberate copy for archival.

## Top-Level Layout

```
project/
├── problem_files/              # USER-PROVIDED: contest problem + attachments (READ-ONLY)
├── crawled_data/               # Optional: external supplementary data
│
├── planning/                   # G1 OUTPUT: problem understanding
├── methods/                    # G2 OUTPUT: method candidates + PoC + final method
├── code/                       # G3 OUTPUT: generated code + reviews
├── results/                    # G4 OUTPUT: experiments + frozen numbers
├── robustness/                 # G4 OUTPUT (Strict): sensitivity analysis
├── paper/                      # G5 + G6 OUTPUT: writing + audits + final
│
├── workspace/                  # Working data
│   ├── data_raw/               # READ-ONLY copy of raw data
│   ├── data_clean/             # Cleaned data copies
│   └── archived/               # [REJECTED] methods
│
├── references/                 # SHARED: algorithm library + visualization standards
├── scratch/                    # TEMPORARY: nothing here must be reproducible
│
└── .claude/skills/             # SKILL DEFINITIONS (not outputs)
```

## Detailed Artifact Map

### planning/ (G1 — problem-analyzer)

| File | Producer | Description |
|------|----------|-------------|
| `problem_parse.md` | problem-analyzer | Human-readable problem decomposition: goals, objects, constraints, data, subquestions |
| `problem_parse.json` | problem-analyzer | Machine-readable version of above |
| `problem_classification.json` | problem-analyzer | Per-subquestion type tags: optimization / prediction / evaluation / mechanism / classification / simulation |
| `symbol_table.md` | problem-analyzer | Unified symbol definitions across all subquestions |
| `model_assumptions.md` | problem-analyzer | Global assumptions: necessary vs. simplifying, with impact assessment |
| `question_dependency.md` | problem-analyzer | Inter-subquestion dependencies (Q2 depends on Q1 output, etc.) |
| `progress_dashboard.md` | workflow-orchestrator | Per-Qx status tracker: current gate, last action, next step |

### methods/Qx/ (G2 — method-engineer)

| File | Producer | Description |
|------|----------|-------------|
| `qx_method_candidates.md` | method-engineer | 2–4 candidate methods with rationale, assumptions, expected outputs |
| `qx_method_iteration_log.md` | method-engineer | Timeline of method selection: what was tried, what was rejected, why |
| `qx_final_method.md` | method-engineer | Final chosen method: full math description, algorithm steps, parameter choices |
| `poc/m1_<name>_poc.py` | method-engineer | ≤30-line PoC script per candidate (Standard/Strict) |

### code/Qx/ (G3 — code-generator + code-reviewer)

| File | Producer | Description |
|------|----------|-------------|
| `qx_*.py` | code-generator | Main model implementation (Python default) |
| `reviews/qx_review.md` | code-reviewer | ≥3/5 pass items with file:line citations |

### code/matlab/Qx/ (G3 — MATLAB variant)

| File | Producer | Description |
|------|----------|-------------|
| `qx_*.m` | code-generator | Main model implementation (MATLAB) |
| `reviews/qx_review.md` | code-reviewer | ≥3/5 pass items with file:line citations |

### results/Qx/ (G4 — result-builder)

| File | Producer | Description |
|------|----------|-------------|
| `experiments/roundN/figures/` | code (via result-builder) | Experiment output figures |
| `experiments/roundN/tables/` | code (via result-builder) | Experiment output tables (CSV) |
| `experiments/roundN/metrics/` | code (via result-builder) | Metrics output (JSON) |
| `experiments/roundN/logs/` | code (via result-builder) | Execution logs |
| `experiments/roundN/run_summary.json` | code (via result-builder) | Exit code, runtime, input/output file hashes — see [run-summary-contract.md](run-summary-contract.md) |
| `reports/qx_final_result_analysis.md` | result-builder | Final analysis of chosen method's results |
| `reports/qx_solution_package.md` | result-builder | Writer-ready package: key numbers, figures, tables, conclusions |
| `frozen_numbers.json` | result-builder | Immutable numerical snapshot (Standard/Strict) |
| `freeze_change_log.md` | result-builder | Log of all unfreeze→re-freeze cycles |

### robustness/Qx/ (G4 Strict — result-builder)

| File | Producer | Description |
|------|----------|-------------|
| `qx_robustness_report.md` | result-builder | Sensitivity, error analysis, baseline comparison (≥5 checked items) |
| `qx_sensitivity.csv` | result-builder | Raw sensitivity data |
| `figures/` | result-builder | Robustness visualization figures |

### paper/ (G5 + G6)

| File | Producer | Description |
|------|----------|-------------|
| `sections/qx.md` | paper-writer | Per-subquestion paper drafts |
| `figures/` | figure-engineer | Type 3 (paper) + Type 4 (appendix) figures |
| `tables/` | paper-writer | Paper-ready tables |
| `audits/consistency_audit.json` | consistency-auditor | Machine-readable consistency audit result |
| `audits/consistency_audit.md` | consistency-auditor | Cross-media consistency check results |
| `final_qa_report.json` | quality-gatekeeper | Machine-readable final delivery gate result |
| `final_qa_report.md` | quality-gatekeeper | Evidence gate + completeness + anti-fabrication audit |
| `final_paper_source.md` | paper-writer | Agent-written Markdown source of full paper |
| `final_paper.docx` | paper-formatter | Formatted Word output |

### workspace/ (working data)

| Directory | Rule | Description |
|-----------|------|-------------|
| `data_raw/` | READ-ONLY | Original contest data — never modified |
| `data_clean/` | Write-once | Cleaned data copies |
| `archived/Qx/<method>_REJECTED_roundN/` | Archive | Rejected methods moved here |

### references/ (shared resources)

| File | Description |
|------|-------------|
| `algorithm-library/01-optimization.md` | Optimization algorithms reference |
| `algorithm-library/02-prediction.md` | Prediction algorithms reference |
| `algorithm-library/03-evaluation.md` | Evaluation algorithms reference |
| `algorithm-library/04-graph.md` | Graph & network algorithms reference |
| `algorithm-library/05-statistics.md` | Statistical analysis reference |
| `algorithm-library/06-comprehensive.md` | Comprehensive methods reference |
| `algorithm-library/07-machine-learning.md` | Machine learning algorithms reference |
| `algorithm-library/quick_matrix.md` | Problem type → algorithm quick-lookup |
| `figure-contract/semantic_palette.md` | Color palette for semantic consistency |
| `figure-contract/figure_standards.md` | SCI/Nature-level figure requirements |

## File Naming Conventions

- Subquestion files: `q1_*`, `q2_*`, `q3_*`, `q4_*` (lowercase 'q')
- Method files: `m1_<descriptive_name>`, `m2_<descriptive_name>`
- Dates in filenames: ISO-8601 (`2026-03-15`)
- Round numbers: `round1`, `round2`, ...
- No spaces in filenames — use underscores

## What Goes Where (Decision Tree)

```
Q: "I need to write a data cleaning script. Where does it go?"
A: code/Qx/data_loader.py or code/Qx/data_clean.py
   (NOT .claude/skills/data-engineer/scripts/ — those are templates)

Q: "I have experiment output figures. Where do they go?"
A: results/Qx/experiments/roundN/figures/

Q: "I'm writing a paper section for Q2. Where does it go?"
A: paper/sections/q2.md

Q: "I rejected method m2 for Q3. Where does it go?"
A: workspace/archived/Q3/m2_<name>_REJECTED_round1/

Q: "I need to look up how ARIMA works. Where is it?"
A: references/algorithm-library/02-prediction.md

Q: "I want to check if the paper's numbers are consistent with code."
A: Run consistency-auditor → paper/audits/consistency_audit.md

Q: "Where is the final deliverable?"
A: paper/final_paper.docx (and paper/final_paper_source.md)
```
