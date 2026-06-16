# Design Philosophy — math-gate

## Where This Comes From

math-gate 是对三个现有数学建模 Skill 项目的系统性重构：

| 来源项目 | 核心优点 | 核心缺陷 |
|---------|---------|---------|
| **math-modeling-skill** (XiaoMaColtAI) | 7 类算法参考库、三人角色分工、优秀论文库、灵活创新 | 无门禁、无数值冻结、无审计层、无防漂移 |
| **MathModel-Skill** (yushui2022) | 防漂移三件套、JSON 契约通信、三端分发、形式完整 | 只有 1 个 QA、无 frozen numbers、无 PoC 要求、无正式代码审查 |
| **Mathmodeling-skills** (KyrieZhang329) | Frozen numbers、PoC 门禁、三重正交审计、被拒方案归档、变更传播规则 | 过度工程化、无内置 .docx、灵活性最低、无 Trae 支持 |

math-gate 不是简单的"取并集"，而是对三个项目的优缺点进行系统性分析后的重新设计。

## Core Trade-off: Flexibility vs. Rigor

三个项目的核心矛盾在于：**灵活性和严谨性是一根光谱的两端**。

```
灵活探索 ←───────────────────────────────→ 工程保障
    │                                            │
math-modeling-skill    MathModel-Skill    Mathmodeling-skills
  (自由组合算法)      (智能编排流程)      (硬门禁+审计+冻结)
```

数学建模的真实需求不是固定在光谱的某一点：
- 一个 2 问的纯优化题不需要 26 个 skill 全线压上
- 一个 4 问的机理+预测混合题容不得跳过 PoC

**解决方案：分级门禁系统。** 不是一刀切的"严"或"松"，而是按题目复杂度动态调整门禁强度。

## The Mode System

```
          Light Mode            Standard Mode          Strict Mode
          ──────────            ─────────────          ───────────
When:     ≤2 subquestions       3–4 subquestions       ≥4 subquestions
          Single problem type   Mixed types            Mechanism + prediction
          Practice / homework   School contest         National contest

G2:       1 candidate, no PoC   ≥2 candidates,         ≥2 candidates,
                                primary has PoC        all have PoC + baseline

G3:       Code runs             Review ≥3 pass items   Review ≥5 pass items
                                                       + constraint table

G4:       Plain results         frozen_numbers.json    frozen_numbers.json
          CSV/JSON only                                + robustness report

G6:       1 auditor pass        2 auditor pass         2 auditor pass
                                                        (all sub-items ✅)
```

## What We Kept from Each Source

### From Mathmodeling-skills (engineering rigor)
- ✅ **Frozen Numbers Convention** — the single most valuable design element
- ✅ **PoC Gate (G2)** — catches "elegant on paper, infeasible on data" early
- ✅ **Orthogonal Audit Layer** — two auditors catch different failure modes
- ✅ **Rejected-Method Archival** — keeps main tree clean
- ✅ **Change-Propagation Rule (P1)** — prevents stale downstream artifacts
- ✅ **Three Critical Rules** — method→result→paper chain integrity

### From MathModel-Skill (orchestration intelligence)
- ✅ **Anti-Drift Trio** — preflight + workflow_guard + context-memory
- ✅ **JSON Contract Communication** — skills don't rely on chat memory
- ✅ **Multi-Platform Distribution** — Claude Code + Codex + Trae
- ✅ **Formal .docx Output** — paper-formatter with format gate
- ✅ **Evidence Gate** — check real results before writing paper

### From math-modeling-skill (knowledge base)
- ✅ **Algorithm Reference Library** — 7 categories as on-demand resource
- ✅ **Figure Contract + Semantic Palette** — publication-quality visuals
- ✅ **Excellent Paper Library** concept — reference papers for learning

## What We Changed

### 26 → 13 core skills (from Mathmodeling-skills)
Mathmodeling-skills had 26 skills, many with overlapping responsibilities:
- `problem-parser` + `problem-classifier` → merged into `problem-analyzer`
- `method-selector` + `model-assumptions-builder` + `final-method-explainer` → merged into `method-engineer`
- `data-auditor-cleaner` + data cleaning logic → merged into `data-engineer`
- `python-model-code-generator` + `matlab-model-code-generator` + `code-reviewer` router → merged into `code-generator` + `code-reviewer`
- `result-report-generator` + `robustness-checker` + `solution-package-builder` → merged into `result-builder`
- `figure-table-planner` + `math-figure-generator` → merged into `figure-engineer`
- `paper-section-writer` + `paper-polisher` + `reference-manager` → merged into `paper-writer`
- `consistency-auditor` + `completeness-auditor` + `quality-assurance-auditor` → merged into `consistency-auditor` + `quality-gatekeeper`

This reduces fragmentation while preserving every function, while still keeping one explicit entry skill (`using-math-gate`) for routing.

### 3 auditors → 2 auditors
The three auditors in Mathmodeling-skills (consistency / completeness / QA) had significant overlap between completeness and QA. The new design:
- `consistency-auditor` — strictly cross-media number/symbol/file match
- `quality-gatekeeper` — evidence gate + completeness + anti-fabrication in one pass

### Added: built-in algorithm reference
math-modeling-skill's 7-category algorithm library is preserved as an auxiliary skill. It doesn't participate in the gate pipeline but is available on-demand when the modeler needs quick reference.

### Added: .docx native support
Mathmodeling-skills relies on external LaTeX. math-gate includes `paper-formatter` for native .docx generation with format checks (word count, heading hierarchy, figure/table citations).

### Added: Light Mode
Neither MathModel-Skill nor Mathmodeling-skills had a lightweight mode. For simple problems, the full pipeline is overkill. Light Mode skips PoC, formal code review, and frozen numbers while maintaining basic quality checks.

## Anti-Patterns We Explicitly Avoid

1. **One-button paper generator** — this is a workflow system, not a black box
2. **Fragile chat memory** — JSON contracts + file evidence, not "Agent remembers"
3. **Invisible quality** — every check produces a file on disk
4. **Silent number drift** — frozen numbers convention prevents it
5. **Method clutter** — rejected methods auto-archive
6. **Over-engineering simple problems** — Light Mode exists for a reason
7. **Under-engineering hard problems** — Strict Mode catches what Light Mode misses

## The Skill Contract

Every skill in math-gate follows this contract:

```yaml
name: skill-name
description: One-liner for the skill index
gate: G1-G6 (or "auxiliary")
mode: light | standard | strict  (which modes this skill is required in)
inputs: [list of required upstream files]
outputs: [list of files this skill must produce]
pass_criteria: [what "done" means for this skill — always file-based, never verbal]
```

This ensures every skill knows (a) what it needs, (b) what it produces, and (c) how its success is measured.
