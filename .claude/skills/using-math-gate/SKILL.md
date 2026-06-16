---
name: using-math-gate
description: Use when starting any math modeling contest task — user provides a problem PDF, asks to "analyze this problem", "write a modeling paper", or mentions CUMCM/MCM/math modeling. MUST be invoked before ANY other skill including clarifying questions. Routes to workflow-orchestrator.
---

<EXTREMELY-IMPORTANT>
If there is even a 1% chance a math modeling skill applies, you MUST invoke it.

This is not negotiable. You do not have a choice.
</EXTREMELY-IMPORTANT>

# Using math-gate

## The Rule

When a user asks about math modeling, invoke `workflow-orchestrator` BEFORE any response — even clarifying questions. The orchestrator determines the current stage and mode.

```
User message → invoke workflow-orchestrator → follow its routing
```

Never invoke `problem-analyzer`, `code-generator`, or `paper-writer` directly — let the orchestrator route you.

## Skill Chain

The orchestrator will route you through this chain. **After each skill, STOP and ask the user to confirm before proceeding to the next.**

```
workflow-orchestrator → [ASK] → problem-analyzer → [ASK] → method-engineer → [ASK]
                      → code-generator → [ASK] → code-reviewer → [ASK]
                      → result-builder → [ASK] → figure-engineer → [ASK]
                      → paper-writer → [ASK] → paper-formatter → [ASK]
                      → consistency-auditor → [ASK] → quality-gatekeeper
```

**Iron Law: You may NOT run two skills back-to-back without the user's explicit "go ahead" between them.**

## Red Flags — STOP and Re-Route

| Thought | Reality |
|---------|---------|
| "I'll just start writing code" | No method plan → no code. Invoke method-engineer first. |
| "Let me skip the orchestrator" | You'll miss mode detection. Invoke it. |
| "This problem is simple" | Light mode exists for a reason. Still go through gates. |
| "I remember how this skill works" | Skills evolve. Read current version. |
| "I'll clean data while modeling" | Separate skills. Let orchestrator route. |
| "Just this once I'll skip PoC" | No PoC → method not validated. Iron law. |
| "I'll run the next skill without asking" | User must confirm every gate transition. STOP and ask. |
| "The user said 'go ahead' earlier so I'll keep going" | Each step needs its own confirmation. One 'yes' ≠ blanket approval. |

## Recovery

Lost track of where you are?

```bash
python .claude/skills/workflow-orchestrator/scripts/workflow_guard.py --status
```

Read the report. Follow `recommended_skill`.
