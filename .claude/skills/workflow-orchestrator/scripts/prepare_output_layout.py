#!/usr/bin/env python3
"""Prepare output directories at project root. Called by preflight_check.py."""

from pathlib import Path

ROOT = Path.cwd()

DIRS = [
    "planning", "methods", "code", "results", "robustness",
    "paper/sections", "paper/figures", "paper/tables", "paper/audits",
    "workspace/data_raw", "workspace/data_clean", "workspace/archived",
    "workspace/papers", "scratch",
]

for d in DIRS:
    (ROOT / d).mkdir(parents=True, exist_ok=True)

# .gitkeep files
for d in ["workspace/data_raw", "workspace/data_clean", "workspace/archived",
          "workspace/papers", "scratch"]:
    keep = ROOT / d / ".gitkeep"
    if not keep.exists():
        keep.write_text("", encoding="utf-8")

print("[PASS] 项目目录结构已创建")
