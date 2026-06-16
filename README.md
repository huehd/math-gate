# math-gate

### 分级门禁 · Frozen Numbers · PoC 验证 · 正交审计

[![Skills](https://img.shields.io/badge/skills-16-2563eb)](#skill-清单)
[![Superpowers](https://img.shields.io/badge/Superpowers%20aligned-E28E2C)](https://github.com/obra/superpowers)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-native-E28E2C)](#安装)
[![Codex](https://img.shields.io/badge/Codex-native-111827)](#安装)
[![Trae](https://img.shields.io/badge/Trae-native-0ea5e9)](#安装)

**math-gate** 遵循 [Superpowers](https://github.com/obra/superpowers) 方法论——每个 skill 有 `<HARD-GATE>` 硬门禁、Rationalization Table 预判借口、Red Flags 自检列表。基于对三个现有数学建模 Skill 项目的系统性分析重新设计，把数学建模比赛拆成可控、可检查、可重跑的完整工作流。

```text
G1 读题 → G2 选方法(PoC) → G3 写代码(审查) → G4 出结果(冻结) → G5 写论文 → G6 审计(双层)
```

## 它解决什么问题

普通“数学建模写论文”类 Agent 常见的失败方式，不是不会生成文字，而是：

- 方法看起来优雅，但一上真实数据就跑不通
- 凌晨修了代码，论文里的数字还是旧的
- 聊天里说“检查过了”，但磁盘上没有任何可验证证据
- 中断一轮对话后，不知道现在该接着跑哪个 skill

`math-gate` 的目标不是一键出论文，而是把这些高风险失误前移成显式门禁。

## 首页概览

**Workflow Architecture**

```mermaid
flowchart LR
    A[problem_files/] --> B[workflow-orchestrator]
    B --> C[problem-analyzer<br/>G1]
    C --> D[method-engineer<br/>G2]
    D --> E[code-generator<br/>G3]
    E --> F[code-reviewer<br/>G3]
    F --> G[result-builder<br/>G4]
    G --> H[paper-writer / formatter<br/>G5]
    H --> I[consistency-auditor<br/>G6-L1]
    I --> J[quality-gatekeeper<br/>G6-L2]

    style B fill:#bbdefb,color:#0d47a1
    style G fill:#c8e6c9,color:#1a5e20
    style I fill:#fff3e0,color:#e65100
    style J fill:#f3e5f5,color:#7b1fa2
```

**Evidence Chain**

```mermaid
flowchart LR
    A[code/Qx/*.py] --> B[results/Qx/experiments/roundN/]
    B --> C[frozen_numbers.json]
    C --> D[paper/final_paper_source.md]
    B --> E[run_summary.json]
    C --> F[final_qa_report.json]
    E --> F
    D --> F

    style C fill:#c8e6c9,color:#1a5e20
    style E fill:#bbdefb,color:#0d47a1
    style F fill:#f3e5f5,color:#7b1fa2
```

## 三个来源的精华融合

| 来源 | 吸收的优点 |
|------|-----------|
| **math-modeling-skill** | 7 类算法参考库、Figure Contract 可视化、优秀论文资源 |
| **MathModel-Skill** | 防漂移三件套、JSON 契约通信、三端分发、.docx 格式门禁 |
| **Mathmodeling-skills** | Frozen Numbers 冻结、PoC 门禁、正交审计、被拒方案归档、变更传播规则 |

## 核心差异

### 1. 分级门禁系统

不是一刀切的"严"或"松"——按题目复杂度自动判定模式：

| | Light Mode | Standard Mode | Strict Mode |
|---|---|---|---|
| 何时用 | ≤2问，单一题型 | 3-4问，混合题型 | ≥4问，机理+预测 |
| G2 方法验证 | 1候选，无PoC | 主候选有PoC | **所有候选有PoC** |
| G3 代码审查 | 可运行 | **≥3 pass items** | ≥5 + 不等式方向表 |
| G4 结果冻结 | 普通结果文件 | **frozen_numbers.json** | + 稳健性报告 |
| G6 审计 | 1审计pass | **2审计全部pass** | 所有子项✅ |

### 2. Frozen Numbers Convention

```
code → results → frozen_numbers.json (不可变) → paper
```

改一个数字需要：**解冻 → 修改 → 重冻结**。不能默默改代码让论文数字漂移。

### 3. PoC 门禁（G2）

每个候选方法附 ≤30 行概念验证脚本 + 在真实数据上跑出的可行性数字。**"方法看起来优雅但跑不通数据"在 G2 就被拦截，不会拖到截止日前才发现。**

### 4. 正交审计层（G6）

两个独立审计者，一个检查"数据对不对"（consistency），一个检查"流程全不全"（gatekeeper）。任一失败 → 阻塞交付。

## Skill 清单

### 13 个核心 Skill（参与门禁流程）

| # | Skill | Gate | 一句话职责 |
|---|-------|------|-----------|
| 0 | `using-math-gate` | — | 引导 skill：确保任何数学建模任务走正确入口 |
| 1 | `workflow-orchestrator` | — | 总调度：判定模式、评估门禁、路由 |
| 2 | `problem-analyzer` | G1 | 读题→拆题→分类→符号表 |
| 3 | `method-engineer` | G2 ★ | 候选方法+PoC+最终方法详解 |
| 4 | `data-engineer` | G2 | 数据审计+清洗+数据计划 |
| 5 | `code-generator` | G3 | Python/MATLAB 代码生成 |
| 6 | `code-reviewer` | G3 | 代码审查+强制落盘(file:line) |
| 7 | `result-builder` | G4 ★ | 实验+分析+材料包+frozen_numbers |
| 8 | `figure-engineer` | G5 | 图表规划+出版级生成+render-check |
| 9 | `paper-writer` | G5 | 论文写作+润色+引用（≥3类讨论） |
| 10 | `paper-formatter` | G5 | .docx 生成+格式门禁 |
| 11 | `consistency-auditor` | G6 L1 | 跨媒介数字/符号/文件一致性 |
| 12 | `quality-gatekeeper` | G6 L2 | 证据门禁+完整性+反造假 |

### 3 个辅助 Skill（按需使用）

| # | Skill | 一句话职责 |
|---|-------|-----------|
| A1 | `algorithm-reference` | 7 类算法参考 + 快速决策矩阵 |
| A2 | `paper-search` | 学术文献搜索 (OpenAlex) |
| A3 | `context-memory` | 长对话断点持久化 |

## 安装

### 方式 A：克隆到你的建模项目（推荐）

把 math-gate 克隆到你的建模项目目录，skill 自动生效：

```bash
cd your-contest-project
git clone https://github.com/huehd/math-gate.git .math-gate-tmp

# 复制需要的文件到项目根目录
mv .math-gate-tmp/.claude .claude
mv .math-gate-tmp/CLAUDE.md .
mv .math-gate-tmp/AGENTS.md .
mv .math-gate-tmp/references .
mv .math-gate-tmp/requirements.txt .

# 清理临时目录
rm -rf .math-gate-tmp

# 安装依赖
pip install -r requirements.txt
```

Then create `problem_files/` in your project root and place your problem statement and attachments there.

### 方式 B：全局安装（所有项目可用）

#### Claude Code

```bash
git clone https://github.com/huehd/math-gate.git
cd math-gate
mkdir -p ~/.claude/skills
cp -R .claude/skills/* ~/.claude/skills/
```

每个建模项目根目录需要放入 `CLAUDE.md` 和 `references/`。

#### Codex

```bash
git clone https://github.com/huehd/math-gate.git
cd math-gate
mkdir -p ~/.codex/skills
cp -R .claude/skills/* ~/.codex/skills/
```

每个建模项目根目录需要放入 `AGENTS.md` 和 `references/`。

#### Trae

```bash
git clone https://github.com/huehd/math-gate.git
cd math-gate
mkdir -p ~/.trae/skills
cp -R .claude/skills/* ~/.trae/skills/
```

每个建模项目根目录需要放入 `AGENTS.md` 和 `references/`。

## 项目结构

### 使用前（你只需准备这个）

```
your-contest-project/
└── problem_files/              # ← Put your problem PDF and data here
    ├── problem.pdf
    ├── attachment_1_data.csv
    └── attachment_2_data.xlsx
```

### 使用后（Agent 自动生成）

```
your-contest-project/
├── problem_files/              # Contest problem & attachments (user-provided, read-only)
├── planning/                   # Problem parse, classification, symbol table, checkpoint
├── methods/Qx/                 # Method candidates, PoC scripts, final method
├── code/Qx/                    # Model code + review reports
├── results/Qx/                 # Experiment results + frozen_numbers.json
├── robustness/Qx/              # Sensitivity analysis (Strict mode)
├── paper/                      # Sections, figures, audits, final_paper.docx
├── workspace/
│   ├── data_raw/               # Raw data copy (read-only)
│   ├── data_clean/             # Cleaned data
│   ├── archived/               # [REJECTED] methods
│   └── papers/                 # Reference PDFs
└── scratch/                    # 临时文件
```

## 首次使用

1. Create `problem_files/` in your project root and place the problem PDF and all data attachments there
2. Tell your agent: **"Start generating the math modeling paper"**

Or more explicitly:

```
I've placed the problem and attachments in problem_files/.
Please use math-gate, starting from workflow-orchestrator.
```

## Quickstart Demo

如果你想先看一个最小但完整的展示样例，而不是直接把它接进正式比赛项目，可以先看：

- [examples/quickstart/README.md](examples/quickstart/README.md) - 如何把示例题面放进你的建模项目
- [examples/quickstart/demo_snapshot.md](examples/quickstart/demo_snapshot.md) - 端到端关键产物快照

你也可以直接在项目根目录运行验证脚本（不依赖 Agent）：

```bash
python examples/quickstart/demo_verify.py
```

这个示例重点展示 3 个能力：

- `planning/workflow_guard_report.json`：中断后可恢复，知道下一步该调用哪个 skill
- `results/Q1/frozen_numbers.json`：数字冻结并带 provenance
- `paper/final_qa_report.json`：最终交付前有 evidence/completeness/anti-fabrication 门禁

## 继续中断的项目

```bash
python .claude/skills/workflow-orchestrator/scripts/workflow_guard.py --status
```

## 文档

| 文档 | 内容 |
|------|------|
| [CLAUDE.md](CLAUDE.md) | 完整门禁规则 + 项目约定 |
| [docs/design-philosophy.md](docs/design-philosophy.md) | 设计哲学与三项目对比 |
| [docs/gate-contracts.md](docs/gate-contracts.md) | G1-G6 门禁契约 |
| [docs/frozen-numbers-convention.md](docs/frozen-numbers-convention.md) | 数值冻结约定 |
| [docs/output-layout.md](docs/output-layout.md) | 输出产物布局 |
| [docs/run-summary-contract.md](docs/run-summary-contract.md) | run_summary.json 字段契约 |

## 与三个原项目的关键差异

| | math-modeling-skill | MathModel-Skill | Mathmodeling-skills | **math-gate** |
|---|---|---|---|---|
| Superpowers 对齐 | 无 | 无 | 无 | **HARD-GATE + Rationalization + Red Flags** |
| 门禁 | 无 | 非正式 | 6门禁·一刀切 | **6门禁·三级可调** |
| 数值冻结 | 无 | 无 | ✅ | **✅ + 分级** |
| PoC | 无 | 无 | ✅ | **✅ + 分级** |
| 审计层 | 无 | 1层 | 3层（有重叠） | **2层（正交）** |
| .docx 支持 | ✅ | ✅ | 无 | **✅** |
| 算法参考 | ✅ 7类 | 无 | 无 | **✅ 辅助加载** |
| 防漂移 | 无 | ✅ | 弱 | **✅ 三件套** |
| 被拒归档 | 无 | 无 | ✅ | **✅** |
| Skill 数量 | 3角色+4工具 | 10 | 26 | **13核心+3辅助（共16）** |

## 设计原则

> 把 Mathmodeling-skills 的工程严谨性（frozen numbers + PoC + 审计）作为骨架，套上 MathModel-Skill 的防漂移编排能力（guard + memory）作为神经系统，再注入 math-modeling-skill 的算法参考库作为知识血液——最后用一个分级门禁系统让简单题不杀鸡用牛刀。

## License

MIT
