# math-gate for Codex

你正在一个安装了 math-gate 的 Codex 项目中工作。

## Start Rule

任何数学建模任务都先调用 `using-math-gate` skill，它会路由到正确的 skill。

## Workspace Layout

```
project/
├── problem_files/          # 赛题与附件（用户提供）
├── planning/               # G1: parse + classification
├── methods/Qx/             # G2: candidates + PoC + final method
├── code/Qx/                # G3: generated code + reviews
├── results/Qx/             # G4: experiments + frozen_numbers.json
├── paper/                  # G5+G6: sections + audits + final
├── workspace/data_raw/     # 只读原始数据
├── workspace/data_clean/   # 清洗后数据
└── workspace/archived/     # [REJECTED] 方法
```

## 硬约定

- `workspace/data_raw/` 永不修改
- `frozen_numbers.json` 永不手动编辑（解冻→修改→重冻结）
- `[REJECTED]` 方法自动归档
- 所有生成代码 `SEED = 2026`
- **用户确认门禁**：每个 skill 完成且 gate 通过后，必须停下询问用户是否继续。两个 skill 之间不允许连跑，必须等用户明确说"继续"。

## 恢复中断的项目

```bash
python .claude/skills/workflow-orchestrator/scripts/workflow_guard.py --status
```
