# Quickstart Example

这个示例的目标不是生成高质量论文，而是验证 `math-gate` 的主链路能够跑通，并让你快速看到这个项目最核心的三件事：

1. `workflow-orchestrator` 能识别当前阶段并给出下一步建议
2. `result-builder` 能生成带 provenance 的 `frozen_numbers.json`
3. `quality-gatekeeper` 能输出最终 QA 结论

## 示例内容

这是一个非常小的 2 问优化题，用于触发 Light/Standard 风格的基本流程：

- Q1: 整数规划选择公交线路以最小化成本
- Q2: 多目标 Pareto 分析

目录说明：

- `problem_files/sample_problem.txt`：示例题面
- `problem_files/sample_data.csv`：示例数据
- `demo_snapshot.md`：端到端产物快照，展示理想情况下会落盘哪些关键文件

## 快速验证（无需 Agent）

如果你只想快速验证主链路是否正常，运行：

```bash
python examples/quickstart/demo_verify.py
```

这个脚本会在临时目录中构造最小项目、依次运行 `workflow_guard`、`freeze_numbers`、`evidence_gate`，并自动验证篡改检测。

预期输出末尾是 `ALL CHECKS PASSED`。

## 使用方式（通过 Agent）

1. 安装依赖：`pip install -r requirements.txt`
2. 在你的建模项目根目录创建 `problem_files/`
3. 将本目录下的 `sample_problem.txt` 和 `sample_data.csv` 复制到你的项目 `problem_files/`
4. 对 Agent 说：`Please use math-gate, starting from workflow-orchestrator.`

## 建议验证的关键产物

跑完最小主链后，至少检查这些文件是否出现：

- `planning/preflight_report.json`
- `planning/workflow_guard_report.json`
- `results/Q1/frozen_numbers.json`
- `paper/final_qa_report.json`

如果你只是想理解项目结构而不是立刻运行，可以直接阅读 [demo_snapshot.md](demo_snapshot.md)。

## 这个示例验证了什么

- 入口是否统一：所有数学建模任务是否先经过 `workflow-orchestrator`
- 状态机是否可恢复：`workflow_guard.py --status` 能否正确判断下一步
- 证据链是否完整：冻结数字是否能追溯到结果文件、运行摘要和产出脚本
- 最终门禁是否有效：篡改结果后是否会被 QA 拦下

## 注意

这是最小示例，只用于验证 workflow 和产物契约，不代表正式比赛论文质量，也不覆盖严格模式的稳健性分析。
