#!/usr/bin/env python3
"""
Context Memory Updater — 长对话断点更新。
Usage:
    python update_memory.py --step S4 --skill result-builder --action "froze Q1"
    python update_memory.py --complete "methods/Q1/qx_final_method.md"
"""

import json, sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path.cwd()
PLANNING = ROOT / "planning"
MEMORY_PATH = PLANNING / "workflow_memory.json"
MEMORY_MD_PATH = PLANNING / "workflow_memory.md"


def load_memory():
    if MEMORY_PATH.exists():
        try: return json.loads(MEMORY_PATH.read_text(encoding="utf-8"))
        except: pass
    return {
        "project": "未命名", "mode": "standard",
        "current_step": "S0", "next_step": "S1",
        "recommended_skill": "problem-analyzer",
        "last_updated": "", "completed_artifacts": [],
        "blockers": [], "next_action": "运行 preflight_check.py",
    }


def save_memory(mem):
    mem["last_updated"] = datetime.now(timezone.utc).isoformat()
    PLANNING.mkdir(parents=True, exist_ok=True)
    MEMORY_PATH.write_text(json.dumps(mem, indent=2, ensure_ascii=False), encoding="utf-8")
    md = [f"# Workflow Memory\n**项目**: {mem.get('project')} | **模式**: {mem.get('mode')}\n",
          f"**当前**: {mem.get('current_step')} → {mem.get('next_step')} → {mem.get('recommended_skill')}\n",
          f"\n## 已完成\n"]
    for a in mem.get("completed_artifacts", []): md.append(f"- ✅ {a}\n")
    if mem.get("blockers"):
        md.append("\n## 阻塞\n")
        for b in mem["blockers"]: md.append(f"- ❌ {b}\n")
    md.append(f"\n## 下一步\n{mem.get('next_action','')}\n")
    MEMORY_MD_PATH.write_text("".join(md), encoding="utf-8")


def run(step=None, skill=None, action=None, complete=None, blocker=None, mode=None):
    mem = load_memory()
    if step: mem["current_step"] = step.upper()
    if skill: mem["recommended_skill"] = skill
    if action: mem["next_action"] = action
    if complete and complete not in mem["completed_artifacts"]:
        mem["completed_artifacts"].append(complete)
    if blocker: mem["blockers"].append(blocker)
    if mode: mem["mode"] = mode
    save_memory(mem)
    print(f"✅ Memory 已更新 | 阶段: {mem['current_step']} | Skill: {mem['recommended_skill']}")


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--step"); p.add_argument("--skill"); p.add_argument("--action")
    p.add_argument("--complete"); p.add_argument("--blocker"); p.add_argument("--mode")
    args = p.parse_args()
    if not any([args.step, args.skill, args.action, args.complete, args.blocker, args.mode]):
        mem = load_memory()
        print(f"项目: {mem.get('project')} | 模式: {mem.get('mode')}")
        print(f"阶段: {mem.get('current_step')} → {mem.get('recommended_skill')}")
    else:
        run(args.step, args.skill, args.action, args.complete, args.blocker, args.mode)
