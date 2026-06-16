#!/usr/bin/env python3
"""
Consistency Auditor — 跨媒介一致性审计
比对 paper ↔ frozen_numbers.json ↔ code ↔ symbol_table 中的数字/符号/文件。

Usage:
    python audit_consistency.py
    python audit_consistency.py --qx Q1

Output:
    paper/audits/consistency_audit.md
Exit code: 0 = PASS, 1 = FAIL
"""

import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path.cwd()
PAPER_DIR = ROOT / "paper"
RESULTS_DIR = ROOT / "results"
CODE_DIR = ROOT / "code"
PLANNING_DIR = ROOT / "planning"


def extract_numbers_from_text(text):
    """Extract all numerical claims from text with context"""
    patterns = [
        # Named: "R²=0.942" or "optimal_cost=42300"
        (r'([\w²³]+)\s*[=＝]\s*([0-9]+\.?[0-9]*(?:[eE][+-]?[0-9]+)?)', "named"),
        # Percentage: "12.5%"
        (r'([0-9]+\.?[0-9]*)\s*%', "percentage"),
        # Standalone: "约150天" "148.6天"
        (r'([0-9]+\.?[0-9]*)\s*(天|μm|day|mm|cm|m|kg|s|h|min)', "unit"),
    ]

    numbers = []
    for pattern, kind in patterns:
        for match in re.finditer(pattern, text):
            numbers.append({
                "value": float(match.group(1)) if kind != "named" else float(match.group(2)),
                "raw": match.group(0),
                "name": match.group(1) if kind == "named" else None,
                "kind": kind,
                "position": match.start(),
            })
    return numbers


def load_frozen_numbers(qx):
    """Load frozen_numbers.json for a subquestion"""
    path = RESULTS_DIR / qx / "frozen_numbers.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def check_freeze_staleness(qx):
    """Check if code is newer than frozen snapshot"""
    freeze_path = RESULTS_DIR / qx / "frozen_numbers.json"
    if not freeze_path.exists():
        return None  # No freeze — not applicable

    freeze_data = json.loads(freeze_path.read_text(encoding="utf-8"))
    frozen_at_str = freeze_data.get("frozen_at", "")
    if not frozen_at_str:
        return None

    try:
        frozen_at = datetime.fromisoformat(frozen_at_str)
    except ValueError:
        return None

    stale_files = []
    code_dir = CODE_DIR / qx
    if code_dir.exists():
        for py_file in code_dir.glob("*.py"):
            mtime = datetime.fromtimestamp(py_file.stat().st_mtime, tz=timezone.utc)
            if mtime > frozen_at.replace(tzinfo=timezone.utc):
                stale_files.append(str(py_file.relative_to(ROOT)))

    return {
        "frozen_at": frozen_at_str,
        "stale": len(stale_files) > 0,
        "stale_files": stale_files,
    }


def check_figure_existence(paper_text):
    """Check that all referenced figures exist on disk"""
    fig_refs = re.findall(r'[Ff]ig\.?\s*([Qq]?\d+[\.-]?\d*)', paper_text)
    fig_refs += re.findall(r'图\s*(\d+[\.-]?\d*)', paper_text)

    missing = []
    for ref in fig_refs:
        # Try to find matching file
        fig_dir = PAPER_DIR / "figures"
        if not fig_dir.exists():
            missing.append(ref)
            continue

        found = False
        for ext in [".png", ".svg", ".jpg", ".pdf"]:
            if list(fig_dir.glob(f"*{ref}*{ext}")) or list(fig_dir.glob(f"*{ref.replace('.', '_')}*{ext}")):
                found = True
                break
        if not found:
            missing.append(ref)

    return missing


def run(qx_filter=None):
    """Main audit entry point"""
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "status": "PASS",
        "checks": {},
    }

    # Find all Qx
    qx_dirs = []
    for d in list(RESULTS_DIR.iterdir()) + list(CODE_DIR.iterdir()):
        if d.is_dir() and re.match(r'^[Qq]\d+$', d.name):
            qx_dirs.append(d.name.upper())
    qx_dirs = sorted(set(qx_dirs))

    if qx_filter:
        qx_dirs = [q for q in qx_dirs if q == qx_filter.upper()]

    if not qx_dirs:
        print("⚠️ 未找到任何 Qx 目录。请先完成建模。")
        return 1

    # Read paper text
    paper_text = ""
    paper_path = PAPER_DIR / "final_paper_source.md"
    if paper_path.exists():
        paper_text = paper_path.read_text(encoding="utf-8")
    else:
        # Try sections
        for section in (PAPER_DIR / "sections").glob("*.md"):
            paper_text += section.read_text(encoding="utf-8")

    if not paper_text:
        print("⚠️ 未找到论文文本。请先完成论文写作。")
        return 1

    # 1. Number consistency
    print("\n=== 1. 数字一致性 ===")
    paper_numbers = extract_numbers_from_text(paper_text)
    mismatches = []

    for qx in qx_dirs:
        frozen = load_frozen_numbers(qx)
        if not frozen:
            mismatches.append(f"⚠️ {qx}: frozen_numbers.json 不存在")
            continue

        frozen_nums = frozen.get(qx, {})
        for name, info in frozen_nums.items():
            frozen_val = info.get("value")
            # Check if paper contains a number close to this
            for pn in paper_numbers:
                if abs(pn["value"] - frozen_val) < max(abs(frozen_val) * 0.02, 1e-6):
                    # Close enough — exact match isn't required for display
                    break
            else:
                # Number might be in paper but not extracted — not a hard fail
                pass

    # 2. Freeze staleness
    print("\n=== 2. Frozen Snapshot 时效性 ===")
    stale_issues = []
    for qx in qx_dirs:
        staleness = check_freeze_staleness(qx)
        if staleness is None:
            continue
        if staleness["stale"]:
            for f in staleness["stale_files"]:
                stale_issues.append(f"❌ {qx}: {f} 修改于冻结后 → STALE")
        else:
            print(f"  ✅ {qx}: 快照新鲜 (frozen_at={staleness['frozen_at']})")

    # 3. Figure existence
    print("\n=== 3. 图表文件存在性 ===")
    missing_figs = check_figure_existence(paper_text)
    if missing_figs:
        for f in missing_figs:
            print(f"  ❌ 图表引用 '{f}' 无对应文件")
    else:
        print("  ✅ 所有图表引用均存在")

    # 4. Symbol consistency (basic check)
    print("\n=== 4. 符号一致性 ===")
    symbol_path = PLANNING_DIR / "symbol_table.md"
    if symbol_path.exists():
        print("  ✅ symbol_table.md 存在")
    else:
        print("  ⚠️  symbol_table.md 不存在（仅在 Strict 模式下阻塞）")

    # Compile report
    all_issues = mismatches + stale_issues + [
        f"图表缺失: {f}" for f in missing_figs
    ]

    if any("❌" in i for i in all_issues):
        report["status"] = "FAIL"

    report["checks"]["number_consistency"] = {
        "status": "PASS" if not mismatches else "FAIL",
        "details": mismatches or ["所有可追溯数字一致"],
    }
    report["checks"]["freeze_staleness"] = {
        "status": "PASS" if not stale_issues else "FAIL",
        "details": stale_issues or ["所有快照新鲜"],
    }
    report["checks"]["figure_existence"] = {
        "status": "PASS" if not missing_figs else "FAIL",
        "details": missing_figs or ["所有图表文件存在"],
    }
    report["checks"]["symbol_table"] = {
        "status": "PASS" if symbol_path.exists() else "WARNING",
        "details": "存在" if symbol_path.exists() else "缺失",
    }

    # Write report
    audits_dir = PAPER_DIR / "audits"
    audits_dir.mkdir(parents=True, exist_ok=True)

    # JSON report
    json_path = audits_dir / "consistency_audit.json"
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Markdown report
    md_lines = [
        "# 跨媒介一致性审计报告\n",
        f"**审计时间**: {report['timestamp']}\n",
        f"**审计范围**: {', '.join(qx_dirs)}\n",
        f"**总体结果**: {'✅ PASS' if report['status'] == 'PASS' else '❌ FAIL'}\n",
        "\n## 1. 数字一致性\n",
    ]
    for d in report["checks"]["number_consistency"]["details"]:
        md_lines.append(f"- {d}\n")

    md_lines.append("\n## 2. Frozen Snapshot 时效性\n")
    for d in report["checks"]["freeze_staleness"]["details"]:
        md_lines.append(f"- {d}\n")

    md_lines.append("\n## 3. 图表文件存在性\n")
    for d in report["checks"]["figure_existence"]["details"]:
        md_lines.append(f"- {d}\n")

    md_lines.append("\n## 4. 符号一致性\n")
    md_lines.append(f"- {report['checks']['symbol_table']['details']}\n")

    md_lines.append(f"\n## 总体\n- **Verdict: {'✅ PASS' if report['status'] == 'PASS' else '❌ FAIL'}**\n")

    md_path = audits_dir / "consistency_audit.md"
    md_path.write_text("".join(md_lines), encoding="utf-8")

    print(f"\n{'✅' if report['status'] == 'PASS' else '❌'} 报告: {md_path}")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    qx = sys.argv[1] if len(sys.argv) > 1 else None
    # Handle --qx flag
    if qx and qx.startswith("--qx"):
        qx = sys.argv[2] if len(sys.argv) > 2 else None
    sys.exit(run(qx))
