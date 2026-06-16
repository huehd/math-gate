---
name: context-memory
description: Use when completing any major workflow step and the orchestrator routes here — updates the session checkpoint so interrupted work can be resumed.
---

# Context Memory

Persist session state for recovery after interruption.

## Update

```bash
python .claude/skills/context-memory/scripts/update_memory.py --step S<N> --skill <next> --action "<summary>"
```

## Recover

```bash
python .claude/skills/workflow-orchestrator/scripts/workflow_guard.py --status
```

Read `planning/workflow_memory.json`. If guard report and memory disagree, trust the guard.
