---
name: consistency-auditor
description: Use when all paper sections are drafted and you need to verify cross-media consistency — paper numbers match frozen_numbers.json, figure files exist on disk, symbols match symbol_table.md, and frozen snapshots are not stale. This is Gate G6 Layer 1. MUST pass before quality-gatekeeper.
---

# Consistency Auditor

Independent verification that numbers, files, and symbols are consistent across the entire project. This audit OR quality-gatekeeper failing blocks final delivery.

<HARD-GATE>
Do NOT report "PASS" if ANY of these fail: paper number ≠ frozen number, frozen snapshot is stale (code newer than freeze), referenced figure file missing, cross-Qx parameter mismatch.
</HARD-GATE>

## Run

```bash
python .claude/skills/consistency-auditor/scripts/audit_consistency.py
```

Output: `paper/audits/consistency_audit.md`

## Checks

1. **Number match**: every paper number vs `frozen_numbers.json` — exact match required
2. **Freeze staleness**: any `code/Qx/*.py` mtime > `frozen_at` → STALE → FAIL
3. **Figure existence**: every `[Fig X]` reference → file exists in `paper/figures/`
4. **Symbol consistency**: paper symbols vs `planning/symbol_table.md`
5. **Cross-Qx parameters**: same parameter has same value across subquestions

## Rationalization Table

| Excuse | Reality |
|--------|---------|
| "Close enough — I rounded it" | Frozen number is authoritative. Use the exact value. |
| "Re-freezing takes too long" | Stale freeze = paper may have wrong numbers. |
| "The figure will be generated later" | Missing figure = audit FAIL. Generate first. |

## Red Flags

- Mismatch between paper number and frozen number
- Frozen snapshot older than source code
- Referenced figure not on disk
- PASS declared with unresolved mismatches

**All of these mean: FAIL. Fix, re-freeze if needed, re-run.**
