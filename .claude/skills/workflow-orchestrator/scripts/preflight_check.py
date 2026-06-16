#!/usr/bin/env python3
"""
Preflight Check — 启动体检脚本。
检查 problem_files/、Python 依赖、创建输出目录。

Usage:
    python .claude/skills/workflow-orchestrator/scripts/preflight_check.py
Output:
    planning/preflight_report.json
    planning/input_manifest.json
"""

import json, sys, importlib
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path.cwd()
PROBLEM_FILES = ROOT / "problem_files"
PLANNING_DIR = ROOT / "planning"

REQUIRED_PACKAGES = [
    ("numpy", "numpy"), ("pandas", "pandas"), ("scipy", "scipy"),
    ("matplotlib", "matplotlib"), ("docx", "python-docx"),
    ("openpyxl", "openpyxl"), ("PyPDF2", "PyPDF2"),
    ("requests", "requests"), ("sklearn", "scikit-learn"),
]

EXPECTED_DIRS = [
    ROOT / "planning",
    ROOT / "methods",
    ROOT / "code",
    ROOT / "results",
    ROOT / "robustness",
    ROOT / "paper" / "sections",
    ROOT / "paper" / "figures",
    ROOT / "paper" / "tables",
    ROOT / "paper" / "audits",
    ROOT / "workspace" / "data_raw",
    ROOT / "workspace" / "data_clean",
    ROOT / "workspace" / "archived",
    ROOT / "workspace" / "papers",
    ROOT / "scratch",
]

PROBLEM_EXTENSIONS = {".pdf", ".docx", ".doc", ".txt", ".md"}
DATA_EXTENSIONS = {".csv", ".xlsx", ".xls", ".dat", ".txt", ".json", ".mat"}
TEMPLATE_KEYWORDS = ["result", "结果", "template", "模板", "answer", "答案", "submission"]


def check_problem_files():
    errors, warnings = [], []
    empty_info = {"problem_files": [], "data_files": [], "unreadable": []}

    if not PROBLEM_FILES.exists():
        errors.append("problem_files/ 目录不存在。请在项目根目录创建 problem_files/ 并放入赛题和附件数据。")
        return errors, warnings, empty_info

    files = list(PROBLEM_FILES.iterdir())
    if not files:
        errors.append("problem_files/ 为空。请放入赛题 PDF/Word 和附件数据。")
        return errors, warnings, empty_info

    problem_files, data_files, unreadable = [], [], []
    for f in files:
        if f.is_dir(): continue
        ext = f.suffix.lower()
        if ext in PROBLEM_EXTENSIONS: problem_files.append(f)
        elif ext in DATA_EXTENSIONS: data_files.append(f)
        else: unreadable.append(f)

    if not problem_files:
        errors.append(f"未找到可读的赛题文件。支持格式: {', '.join(PROBLEM_EXTENSIONS)}")

    return errors, warnings, {
        "problem_files": [f.name for f in problem_files],
        "data_files": [f.name for f in data_files],
        "unreadable": [f.name for f in unreadable],
    }


def classify_attachments(files_info):
    manifest = {"attachments": []}
    for fname in files_info.get("data_files", []):
        role = "result_template" if any(kw.lower() in fname.lower() for kw in TEMPLATE_KEYWORDS) else "raw_data"
        manifest["attachments"].append({"filename": fname, "role": role})
    for fname in files_info.get("problem_files", []):
        manifest["attachments"].append({"filename": fname, "role": "problem_statement"})
    return manifest


def check_python_deps():
    errors = []
    for import_name, pip_name in REQUIRED_PACKAGES:
        try: importlib.import_module(import_name)
        except ImportError: errors.append(f"缺少 Python 包: {pip_name}。运行: pip install {pip_name}")
    return errors, []


def create_output_dirs():
    for d in EXPECTED_DIRS:
        d.mkdir(parents=True, exist_ok=True)
    # Create .gitkeep in empty dirs so git tracks them
    for d in [ROOT / "workspace" / "data_raw", ROOT / "workspace" / "data_clean",
              ROOT / "workspace" / "archived", ROOT / "workspace" / "papers",
              ROOT / "scratch"]:
        keep = d / ".gitkeep"
        if not keep.exists():
            keep.write_text("", encoding="utf-8")


def run():
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "PASS", "errors": [], "warnings": [], "checks": {},
    }

    pf_errors, pf_warnings, files_info = check_problem_files()
    report["errors"].extend(pf_errors)
    report["warnings"].extend(pf_warnings)
    report["checks"]["problem_files"] = {"status": "PASS" if not pf_errors else "FAIL", "details": files_info}

    dep_errors, dep_warnings = check_python_deps()
    report["errors"].extend(dep_errors)
    report["warnings"].extend(dep_warnings)
    report["checks"]["python_deps"] = {"status": "PASS" if not dep_errors else "FAIL"}

    if report["status"] != "FAIL":
        create_output_dirs()
        report["checks"]["output_dirs"] = {"status": "PASS", "details": "项目目录结构已就绪"}

    if report["errors"]:
        report["status"] = "FAIL"

    PLANNING_DIR.mkdir(parents=True, exist_ok=True)
    (PLANNING_DIR / "preflight_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    (PLANNING_DIR / "input_manifest.json").write_text(
        json.dumps(classify_attachments(files_info), indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Preflight Check: {report['status']}")
    for e in report["errors"]: print(f"  [FAIL] {e}")
    for w in report["warnings"]: print(f"  [WARN] {w}")
    if report["status"] == "PASS":
        print("[PASS] 所有检查通过。可以开始建模。")
        print(f"   报告: planning/preflight_report.json")
        print(f"   附件清单: planning/input_manifest.json")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(run())
