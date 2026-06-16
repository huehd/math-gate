# Quickstart Demo Snapshot

这个文档展示 `math-gate` 在一个最小示例上的关键落盘结果，帮助在不完整跑一遍 Agent 的情况下快速理解项目的输入输出形态。

## 输入

```text
problem_files/
├── sample_problem.txt
└── sample_data.csv
```

## 期望主链路

```text
workflow-orchestrator
→ problem-analyzer
→ method-engineer
→ code-generator
→ code-reviewer
→ result-builder
→ paper-writer / paper-formatter
→ consistency-auditor
→ quality-gatekeeper
```

## 关键输出树

```text
your-contest-project/
├── planning/
│   ├── preflight_report.json
│   ├── input_manifest.json
│   ├── problem_parse.md
│   ├── problem_parse.json
│   └── workflow_guard_report.json
├── methods/Q1/
│   └── q1_final_method.md
├── code/Q1/
│   ├── q1_model.py
│   └── reviews/q1_review.md
├── results/Q1/
│   ├── experiments/round1/
│   │   ├── metrics/metrics.json
│   │   ├── tables/summary.csv
│   │   └── run_summary.json
│   ├── reports/q1_solution_package.md
│   └── frozen_numbers.json
└── paper/
    ├── final_paper_source.md
    ├── final_paper.docx
    ├── format_check_report.json
    ├── audits/consistency_audit.json
    └── final_qa_report.json
```

## 示例一：`workflow_guard_report.json`

这个文件回答一个最重要的问题：如果中断了，现在应该接着干什么。

```json
{
  "mode": "standard",
  "current_step": "S7",
  "current_description": "一致性审计已通过",
  "recommended_skill": "quality-gatekeeper",
  "next_action": "运行最终质量门禁，检查 evidence/completeness/anti-fabrication"
}
```

这说明该项目不是单轮对话堆出来的，而是有显式状态机。

## 示例二：`frozen_numbers.json`

这个文件展示了本项目最有辨识度的设计：冻结数字不是只记一个值，而是带完整 provenance。

```json
{
  "Q1": {
    "objective": {
      "value": 12.5,
      "source_artifact": "results/Q1/experiments/round1/metrics/metrics.json",
      "source_kind": "metrics_json",
      "artifact_sha256": "6f0e4f0b5a1f...",
      "run_summary": "results/Q1/experiments/round1/run_summary.json",
      "producing_script": "code/Q1/q1_model.py",
      "source_file": "code/Q1/q1_model.py",
      "source_line": 1,
      "experiment_round": 1,
      "frozen_at": "2026-06-16T12:00:00+00:00",
      "frozen_by_skill": "result-builder"
    }
  }
}
```

这让 `paper -> frozen_numbers -> results artifact -> run_summary -> code` 的链条可以被审计，而不是靠聊天上下文“记住”。

## 示例三：`final_qa_report.json`

最终 QA 报告把三个子检查合并成一个交付结论：

```json
{
  "status": "PASS",
  "summary": {
    "evidence_status": "PASS",
    "completeness_status": "PASS",
    "anti_fabrication_status": "PASS"
  }
}
```

如果你在冻结后篡改 `metrics.json`，`quality-gatekeeper` 会因为哈希不一致而给出 `artifact_hash_mismatch`。


