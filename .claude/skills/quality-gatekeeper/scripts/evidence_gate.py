#!/usr/bin/env python3
"""
Evidence Gate — 最终质量门禁检查器。
验证数值声称可追溯，并汇总 completeness / anti-fabrication 结果。

Usage:
    python evidence_gate.py              # 标准模式
    python evidence_gate.py --official   # 正式交付模式
    python evidence_gate.py --qx Q1      # 只检查指定子问题
"""

import hashlib
import json
import re
import sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path.cwd()
PLANNING_DIR = ROOT / "planning"
RESULTS_DIR = ROOT / "results"
CODE_DIR = ROOT / "code"
METHODS_DIR = ROOT / "methods"
PAPER_DIR = ROOT / "paper"
AUDITS_DIR = PAPER_DIR / "audits"
WORKSPACE_PAPERS = ROOT / "workspace" / "papers"


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def file_sha256(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def detect_mode():
    memory_path = PLANNING_DIR / "workflow_memory.json"
    if memory_path.exists():
        memory = load_json(memory_path)
        if memory:
            return memory.get("mode", "standard")
    return "standard"


def discover_qx_list():
    qx_list = set()
    for base in (RESULTS_DIR, CODE_DIR, METHODS_DIR):
        if not base.exists():
            continue
        for item in base.iterdir():
            if item.is_dir() and re.match(r"^[Qq]\d+$", item.name):
                qx_list.add(item.name.upper())
    return sorted(qx_list)


def list_successful_run_summaries(qx):
    successful = []
    exp_dir = RESULTS_DIR / qx / "experiments"
    if not exp_dir.exists():
        return successful
    for round_dir in sorted(exp_dir.glob("round*")):
        summary_path = round_dir / "run_summary.json"
        if not summary_path.exists():
            continue
        summary = load_json(summary_path)
        if summary and summary.get("exit_code") == 0:
            successful.append(str(summary_path.relative_to(ROOT)))
    return successful


def check_qx_evidence(qx, mode, official=False):
    issues = []
    evidence = []
    frozen_path = RESULTS_DIR / qx / "frozen_numbers.json"
    if mode != "light" and not frozen_path.exists():
        return [{
            "qx": qx,
            "type": "missing_frozen",
            "severity": "HIGH",
            "message": f"{qx}: frozen_numbers.json 不存在",
        }], []

    frozen = load_json(frozen_path) if frozen_path.exists() else {}
    successful_runs = list_successful_run_summaries(qx)
    if official and not successful_runs:
        issues.append({
            "qx": qx,
            "type": "missing_successful_run",
            "severity": "HIGH",
            "message": f"{qx}: 未找到 exit_code=0 的 run_summary.json",
        })

    frozen_entries = frozen.get(qx, {}) if isinstance(frozen, dict) else {}
    for name, info in frozen_entries.items():
        if name == "frozen_at" or str(name).startswith("_"):
            continue
        source_artifact = info.get("source_artifact", "unknown")
        producing_script = info.get("producing_script") or info.get("source_file", "unknown")
        source_line = info.get("source_line", 0)
        run_summary_path = info.get("run_summary", "unknown")

        if source_artifact == "unknown" or not (ROOT / source_artifact).exists():
            issues.append({
                "qx": qx,
                "type": "missing_source_artifact",
                "severity": "HIGH",
                "message": f"{qx}.{name}: 结果来源文件 {source_artifact} 不存在",
            })
            continue
        if producing_script == "unknown" or not (ROOT / producing_script).exists():
            issues.append({
                "qx": qx,
                "type": "missing_producing_script",
                "severity": "HIGH",
                "message": f"{qx}.{name}: 产出脚本 {producing_script} 不存在",
            })
            continue
        if run_summary_path == "unknown" or not (ROOT / run_summary_path).exists():
            issues.append({
                "qx": qx,
                "type": "missing_run_summary",
                "severity": "HIGH" if official else "MEDIUM",
                "message": f"{qx}.{name}: run_summary {run_summary_path} 不存在",
            })
        if not isinstance(source_line, int) or source_line <= 0:
            issues.append({
                "qx": qx,
                "type": "missing_source_line",
                "severity": "MEDIUM" if not official else "HIGH",
                "message": f"{qx}.{name}: source_line 无效",
            })
        artifact_path = ROOT / source_artifact
        expected_hash = info.get("artifact_sha256")
        if expected_hash:
            if file_sha256(artifact_path) != expected_hash:
                issues.append({
                    "qx": qx,
                    "type": "artifact_hash_mismatch",
                    "severity": "HIGH",
                    "message": f"{qx}.{name}: 来源文件哈希与冻结记录不一致",
                })
        evidence.append({
            "qx": qx,
            "name": name,
            "value": info.get("value"),
            "source_artifact": source_artifact,
            "source_kind": info.get("source_kind"),
            "producing_script": producing_script,
            "source_file": producing_script,
            "source_line": source_line,
            "run_summary": run_summary_path,
            "status": "verified" if run_summary_path != "unknown" and (ROOT / run_summary_path).exists() else "missing_run_summary",
        })

    exp_dir = RESULTS_DIR / qx / "experiments"
    if exp_dir.exists():
        for round_dir in sorted(exp_dir.glob("round*")):
            summary_path = round_dir / "run_summary.json"
            if not summary_path.exists():
                if official:
                    issues.append({
                        "qx": qx,
                        "type": "missing_run_summary",
                        "severity": "MEDIUM",
                        "message": f"{qx}/{round_dir.name}: run_summary.json 缺失",
                    })
                continue
            summary = load_json(summary_path)
            if summary and summary.get("exit_code") != 0:
                issues.append({
                    "qx": qx,
                    "type": "run_failed",
                    "severity": "HIGH",
                    "message": f"{qx}/{round_dir.name}: 运行失败",
                })

    return issues, evidence


def check_completeness(qx_list, mode):
    issues = []
    required_common = [
        ("planning/problem_parse.md", "题目解析缺失"),
        ("planning/problem_parse.json", "结构化题目解析缺失"),
        ("paper/final_paper_source.md", "论文源稿缺失"),
        ("paper/final_paper.docx", "Word 论文缺失"),
        ("paper/audits/consistency_audit.json", "一致性审计结果缺失"),
    ]
    for path_str, message in required_common:
        if not (ROOT / path_str).exists():
            issues.append({"type": "missing_artifact", "severity": "HIGH", "message": f"{path_str}: {message}"})

    for qx in qx_list:
        method_ok = any((METHODS_DIR / qx).glob("q*_final_method.md")) or any((METHODS_DIR / qx).glob("q*_method_candidates.md"))
        if not method_ok:
            issues.append({"type": "missing_artifact", "severity": "HIGH", "message": f"{qx}: 方法产物缺失"})

        code_ok = any((CODE_DIR / qx).glob("*.py")) or any((CODE_DIR / qx).glob("*.m"))
        if not code_ok:
            issues.append({"type": "missing_artifact", "severity": "HIGH", "message": f"{qx}: 代码产物缺失"})

        review_ok = any((CODE_DIR / qx / "reviews").glob("*_review.md"))
        if not review_ok:
            issues.append({"type": "missing_artifact", "severity": "HIGH", "message": f"{qx}: 代码审查报告缺失"})

        package_ok = any((RESULTS_DIR / qx / "reports").glob("*_solution_package.md"))
        if not package_ok:
            issues.append({"type": "missing_artifact", "severity": "HIGH", "message": f"{qx}: solution package 缺失"})

        if mode != "light" and not (RESULTS_DIR / qx / "frozen_numbers.json").exists():
            issues.append({"type": "missing_artifact", "severity": "HIGH", "message": f"{qx}: frozen_numbers.json 缺失"})

        if mode == "strict":
            robustness_dir = ROOT / "robustness" / qx
            robustness_ok = robustness_dir.exists() and any(robustness_dir.iterdir())
            if not robustness_ok:
                issues.append({"type": "missing_artifact", "severity": "MEDIUM", "message": f"{qx}: 严格模式稳健性产物缺失"})

    return issues


def extract_reference_lines(paper_text):
    lines = paper_text.splitlines()
    refs = []
    capture = False
    for line in lines:
        stripped = line.strip()
        if re.match(r"^#{1,6}\s*(参考文献|References)\b", stripped, re.IGNORECASE):
            capture = True
            continue
        if capture and re.match(r"^#{1,6}\s+", stripped):
            break
        if capture and stripped:
            refs.append(stripped)
    return refs


def check_anti_fabrication(qx_list):
    issues = []
    paper_source = PAPER_DIR / "final_paper_source.md"
    paper_text = paper_source.read_text(encoding="utf-8") if paper_source.exists() else ""
    reference_lines = extract_reference_lines(paper_text)
    has_reference_files = WORKSPACE_PAPERS.exists() and any(WORKSPACE_PAPERS.glob("*"))

    for ref in reference_lines:
        has_link = bool(re.search(r"https?://|doi\.org/|10\.\d{4,9}/", ref, re.IGNORECASE))
        if not has_link and not has_reference_files:
            issues.append({
                "type": "unverifiable_reference",
                "severity": "HIGH",
                "message": f"参考文献缺少 DOI/URL 且 workspace/papers/ 为空: {ref[:120]}",
            })

    suspicious_patterns = [
        r"according to research",
        r"研究表明",
        r"文献指出",
        r"业内普遍认为",
    ]
    for pattern in suspicious_patterns:
        if re.search(pattern, paper_text, re.IGNORECASE) and not (reference_lines or has_reference_files):
            issues.append({
                "type": "suspicious_claim",
                "severity": "MEDIUM",
                "message": f"检测到疑似无来源论断: {pattern}",
            })

    paper_figures = list((PAPER_DIR / "figures").glob("*")) if (PAPER_DIR / "figures").exists() else []
    if paper_figures:
        successful_runs = []
        for qx in qx_list:
            successful_runs.extend(list_successful_run_summaries(qx))
        if not successful_runs:
            issues.append({
                "type": "unverified_figure",
                "severity": "HIGH",
                "message": "paper/figures/ 下存在图，但未找到成功运行的 run_summary.json",
            })

    return issues


def write_markdown_list(lines, issues):
    if not issues:
        lines.append("- 无问题\n")
        return
    for issue in issues:
        icon = "❌" if issue["severity"] == "HIGH" else "⚠️"
        lines.append(f"- {icon} {issue['message']}\n")


def run(official=False, qx_filter=None):
    mode = detect_mode()
    qx_list = discover_qx_list()
    if qx_filter:
        qx_list = [qx for qx in qx_list if qx == qx_filter.upper()]

    if not qx_list:
        print("[WARN] 未找到任何 Qx 目录。请先完成建模。")
        return 1

    evidence_issues = []
    evidence_items = []
    for qx in qx_list:
        issues, evidence = check_qx_evidence(qx, mode, official)
        evidence_issues.extend(issues)
        evidence_items.extend(evidence)

    completeness_issues = check_completeness(qx_list, mode)
    anti_fabrication_issues = check_anti_fabrication(qx_list)

    def subcheck_status(issues):
        high = [item for item in issues if item["severity"] == "HIGH"]
        medium = [item for item in issues if item["severity"] == "MEDIUM"]
        if high:
            return "FAIL"
        if official and medium:
            return "FAIL"
        return "PASS"

    evidence_status = subcheck_status(evidence_issues)
    completeness_status = subcheck_status(completeness_issues)
    anti_fabrication_status = subcheck_status(anti_fabrication_issues)
    final_status = "PASS" if all(
        status == "PASS"
        for status in (evidence_status, completeness_status, anti_fabrication_status)
    ) else "FAIL"

    evidence_report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": "official" if official else mode,
        "status": evidence_status,
        "summary": {
            "total_qx": len(qx_list),
            "verified": len(evidence_items),
            "high": sum(1 for issue in evidence_issues if issue["severity"] == "HIGH"),
            "medium": sum(1 for issue in evidence_issues if issue["severity"] == "MEDIUM"),
        },
        "issues": evidence_issues,
        "evidence": evidence_items,
    }

    final_report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": "official" if official else mode,
        "status": final_status,
        "summary": {
            "qx": qx_list,
            "evidence_status": evidence_status,
            "completeness_status": completeness_status,
            "anti_fabrication_status": anti_fabrication_status,
        },
        "subchecks": {
            "evidence_gate": evidence_report,
            "completeness": {"status": completeness_status, "issues": completeness_issues},
            "anti_fabrication": {"status": anti_fabrication_status, "issues": anti_fabrication_issues},
        },
    }

    AUDITS_DIR.mkdir(parents=True, exist_ok=True)
    (AUDITS_DIR / "evidence_gate_report.json").write_text(
        json.dumps(evidence_report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (ROOT / "paper" / "final_qa_report.json").write_text(
        json.dumps(final_report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    evidence_md = [
        "# 证据门禁报告\n\n",
        f"**模式**: {'正式' if official else mode}\n\n",
        f"**结果**: {'PASS' if evidence_status == 'PASS' else 'FAIL'}\n\n",
        f"已验证条目: {len(evidence_items)}\n\n",
        "## 问题\n",
    ]
    write_markdown_list(evidence_md, evidence_issues)
    (AUDITS_DIR / "evidence_gate_report.md").write_text("".join(evidence_md), encoding="utf-8")

    final_md = [
        "# 最终质量审计报告\n\n",
        f"**模式**: {'正式' if official else mode}\n\n",
        f"**总体结果**: {'PASS' if final_status == 'PASS' else 'FAIL'}\n\n",
        f"- Evidence Gate: {evidence_status}\n",
        f"- Completeness: {completeness_status}\n",
        f"- Anti-Fabrication: {anti_fabrication_status}\n\n",
        "## Evidence Gate\n",
    ]
    write_markdown_list(final_md, evidence_issues)
    final_md.append("\n## Completeness\n")
    write_markdown_list(final_md, completeness_issues)
    final_md.append("\n## Anti-Fabrication\n")
    write_markdown_list(final_md, anti_fabrication_issues)
    (ROOT / "paper" / "final_qa_report.md").write_text("".join(final_md), encoding="utf-8")

    print(
        f"最终质量门禁: {final_status} | "
        f"Evidence={evidence_status} Completeness={completeness_status} Anti-Fabrication={anti_fabrication_status}"
    )
    for issue in evidence_issues + completeness_issues + anti_fabrication_issues:
        icon = "[FAIL]" if issue["severity"] == "HIGH" else "[WARN]"
        print(f"  {icon} {issue['message']}")
    return 0 if final_status == "PASS" else 1


if __name__ == "__main__":
    official = "--official" in sys.argv
    qx = None
    for index, arg in enumerate(sys.argv):
        if arg == "--qx" and index + 1 < len(sys.argv):
            qx = sys.argv[index + 1].upper()
    sys.exit(run(official, qx))
