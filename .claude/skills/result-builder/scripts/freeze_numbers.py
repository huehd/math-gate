#!/usr/bin/env python3
"""
Freeze Numbers — 生成不可变数值快照
从实验输出中提取数值，并记录结果文件、运行摘要、产出脚本等 provenance。

Usage:
    python freeze_numbers.py --qx Q1 --round 3
    python freeze_numbers.py --qx all --round 1

Output:
    results/Qx/frozen_numbers.json
    results/Qx/freeze_change_log.md (如果是重冻结)
"""

import csv
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path.cwd()
RESULTS_DIR = ROOT / "results"
CODE_DIR = ROOT / "code"


def sha256_of(path: Path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def relative_path(path: Path):
    return path.relative_to(ROOT).as_posix()


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def build_metric_entry(name, value, artifact_path: Path, run_summary, producing_script, round_num):
    return {
        "name": name,
        "value": value,
        "source_artifact": relative_path(artifact_path),
        "source_kind": "metrics_json",
        "artifact_sha256": sha256_of(artifact_path),
        "run_summary": relative_path(artifact_path.parent.parent / "run_summary.json"),
        "producing_script": producing_script,
        "source_file": producing_script,
        "source_line": run_summary.get("source_line", 1) if isinstance(run_summary, dict) else 1,
        "experiment_round": round_num,
    }


def build_table_entry(name, value, artifact_path: Path, row_index, column_name, producing_script, round_num):
    return {
        "name": name,
        "value": value,
        "source_artifact": relative_path(artifact_path),
        "source_kind": "table_csv",
        "artifact_sha256": sha256_of(artifact_path),
        "row_index": row_index,
        "column_name": column_name,
        "run_summary": relative_path(artifact_path.parent.parent / "run_summary.json"),
        "producing_script": producing_script,
        "source_file": producing_script,
        "source_line": 1,
        "experiment_round": round_num,
    }


def infer_producing_script(qx, run_summary):
    if isinstance(run_summary, dict):
        for key in ("producing_script", "entry_script", "script", "source_file"):
            candidate = run_summary.get(key)
            if candidate and (ROOT / candidate).exists():
                return candidate
    code_dir = CODE_DIR / qx
    if code_dir.exists():
        for py_file in sorted(code_dir.glob("*.py")):
            return relative_path(py_file)
        for matlab_file in sorted(code_dir.glob("*.m")):
            return relative_path(matlab_file)
    return "unknown"


def collect_numeric_entries(qx, round_num):
    """从实验结果中提取所有数值及其 provenance"""
    results_path = RESULTS_DIR / qx / "experiments" / f"round{round_num}"
    if not results_path.exists():
        print(f"[FAIL] 实验结果目录不存在: {results_path}")
        return None

    run_summary_path = results_path / "run_summary.json"
    run_summary = load_json(run_summary_path) or {}
    producing_script = infer_producing_script(qx, run_summary)
    entries = {}

    metrics_path = results_path / "metrics" / "metrics.json"
    if metrics_path.exists():
        metrics = load_json(metrics_path)
        if isinstance(metrics, dict):
            for key, val in metrics.items():
                if isinstance(val, (int, float)):
                    entries[key] = build_metric_entry(
                        name=key,
                        value=val,
                        artifact_path=metrics_path,
                        run_summary=run_summary,
                        producing_script=producing_script,
                        round_num=round_num,
                    )

    for csv_file in sorted(results_path.glob("tables/*.csv")):
        try:
            with csv_file.open(encoding="utf-8") as handle:
                reader = csv.DictReader(handle)
                for row_index, row in enumerate(reader, start=1):
                    for column_name, raw_value in row.items():
                        try:
                            value = float(raw_value)
                        except (TypeError, ValueError):
                            continue
                        entry_name = f"{csv_file.stem}_row{row_index}_{column_name}"
                        entries[entry_name] = build_table_entry(
                            name=entry_name,
                            value=value,
                            artifact_path=csv_file,
                            row_index=row_index,
                            column_name=column_name,
                            producing_script=producing_script,
                            round_num=round_num,
                        )
        except Exception:
            continue

    return entries


def build_frozen_snapshot(qx, round_num, entries):
    """构建 frozen_numbers.json"""
    snapshot = {
        qx: {},
        "frozen_at": datetime.now(timezone.utc).isoformat(),
        "frozen_by_skill": "result-builder",
        "experiment_round": round_num,
        "source_dir": f"results/{qx}/experiments/round{round_num}/",
    }

    for name, info in entries.items():
        snapshot[qx][name] = {
            "value": info["value"],
            "source_artifact": info["source_artifact"],
            "source_kind": info["source_kind"],
            "artifact_sha256": info["artifact_sha256"],
            "run_summary": info["run_summary"],
            "producing_script": info["producing_script"],
            "source_file": info["source_file"],
            "source_line": info["source_line"],
            "experiment_round": info["experiment_round"],
            "frozen_at": snapshot["frozen_at"],
            "frozen_by_skill": "result-builder",
        }
        if "row_index" in info:
            snapshot[qx][name]["row_index"] = info["row_index"]
        if "column_name" in info:
            snapshot[qx][name]["column_name"] = info["column_name"]

    return snapshot


def check_existing_freeze(qx):
    """检查是否已有冻结快照"""
    freeze_path = RESULTS_DIR / qx / "frozen_numbers.json"
    if freeze_path.exists():
        existing = json.loads(freeze_path.read_text(encoding="utf-8"))
        return existing.get("frozen_at")
    return None


def log_freeze_change(qx, reason, old_frozen_at):
    """记录冻结变更"""
    log_path = RESULTS_DIR / qx / "freeze_change_log.md"
    log_path.parent.mkdir(parents=True, exist_ok=True)

    entry = (
        f"\n## {datetime.now(timezone.utc).isoformat()} — 重冻结\n"
        f"**原因**: {reason}\n"
        f"**上次冻结**: {old_frozen_at}\n"
    )

    if log_path.exists():
        current = log_path.read_text(encoding="utf-8")
        log_path.write_text(current + entry, encoding="utf-8")
    else:
        log_path.write_text(
            f"# {qx} 冻结变更日志\n\n{entry}",
            encoding="utf-8",
        )


def run(qx, round_num, reason=None):
    """主入口"""
    # Resolve Qx
    if qx == "all":
        qx_list = [d.name for d in RESULTS_DIR.iterdir() if d.is_dir() and d.name.upper().startswith("Q")]
        if not qx_list:
            qx_list = [d.name for d in CODE_DIR.iterdir() if d.is_dir() and d.name.upper().startswith("Q")]
    else:
        qx_list = [qx.upper()]

    for q in qx_list:
        print(f"\n冻结 {q}...")

        # Check if re-freezing
        old_frozen_at = check_existing_freeze(q)
        if old_frozen_at and not reason:
            print(f"[WARN] {q} 已有冻结快照 (frozen_at={old_frozen_at})")
            print(f"   如需重冻结，请提供 --reason 参数并走完: 解冻→修改→重冻结 三步。")
            continue

        # Log change if re-freezing
        if old_frozen_at and reason:
            log_freeze_change(q, reason, old_frozen_at)
            print(f"   已记录变更原因: {reason}")

        # Extract numbers with provenance
        entries = collect_numeric_entries(q, round_num)
        if not entries:
            print(f"[WARN] {q}: 未找到可冻结的数值。请确保实验结果已生成。")
            continue

        # Build snapshot
        snapshot = build_frozen_snapshot(q, round_num, entries)

        # Write
        freeze_path = RESULTS_DIR / q / "frozen_numbers.json"
        freeze_path.parent.mkdir(parents=True, exist_ok=True)
        freeze_path.write_text(
            json.dumps(snapshot, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )

        print(f"[PASS] {q}: {len(entries)} 个数值已冻结 → {freeze_path}")
        for name, info in snapshot[q].items():
            print(
                f"   {name} = {info['value']} "
                f"(artifact: {info['source_artifact']}, script: {info['producing_script']})"
            )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Freeze numerical results")
    parser.add_argument("--qx", required=True, help="Subquestion ID (e.g. Q1, Q2, or 'all')")
    parser.add_argument("--round", type=int, default=1, help="Experiment round number")
    parser.add_argument("--reason", help="Reason for re-freezing (required if re-freezing)")

    args = parser.parse_args()
    run(args.qx.upper(), args.round, args.reason)
