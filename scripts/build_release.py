# math-gate 三端发布打包脚本

import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
DIST = ROOT / "dist"


def clean_dist():
    """清空 dist/ 目录"""
    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir(parents=True)


def build_claude_package():
    """构建 Claude Code 发布包"""
    pkg_dir = DIST / "math-gate-claude"
    pkg_dir.mkdir(parents=True)

    # 复制 skill 文件
    shutil.copytree(ROOT / ".claude", pkg_dir / ".claude")
    shutil.copy2(ROOT / "CLAUDE.md", pkg_dir / "CLAUDE.md")
    shutil.copy2(ROOT / "README.md", pkg_dir / "README.md")
    shutil.copy2(ROOT / "requirements.txt", pkg_dir / "requirements.txt")

    # 复制 references
    shutil.copytree(ROOT / "references", pkg_dir / "references")

    # 打包
    zip_path = DIST / "math-gate-Claude-Code.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in pkg_dir.rglob("*"):
            if "__pycache__" in file.parts:
                continue
            arcname = file.relative_to(DIST)
            zf.write(file, arcname)

    shutil.rmtree(pkg_dir)
    print(f"✅ Claude Code package: {zip_path}")


def build_codex_package():
    """构建 Codex 发布包"""
    pkg_dir = DIST / "math-gate-codex"
    pkg_dir.mkdir(parents=True)

    # Codex 使用 skills/ 而非 .claude/skills/
    shutil.copytree(ROOT / ".claude" / "skills", pkg_dir / "skills")
    shutil.copy2(ROOT / "AGENTS.md", pkg_dir / "AGENTS.md")
    shutil.copy2(ROOT / "README.md", pkg_dir / "README.md")
    shutil.copy2(ROOT / "requirements.txt", pkg_dir / "requirements.txt")
    shutil.copytree(ROOT / "references", pkg_dir / "references")

    zip_path = DIST / "math-gate-Codex.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in pkg_dir.rglob("*"):
            if "__pycache__" in file.parts:
                continue
            arcname = file.relative_to(DIST)
            zf.write(file, arcname)

    shutil.rmtree(pkg_dir)
    print(f"✅ Codex package: {zip_path}")


def build_trae_package():
    """构建 Trae 发布包"""
    pkg_dir = DIST / "math-gate-trae"
    pkg_dir.mkdir(parents=True)

    # Trae 使用 .trae/skills/
    trae_skills = pkg_dir / ".trae" / "skills"
    trae_skills.mkdir(parents=True)
    shutil.copytree(ROOT / ".claude" / "skills", trae_skills, dirs_exist_ok=True)
    shutil.copy2(ROOT / "AGENTS.md", pkg_dir / "AGENTS.md")
    shutil.copy2(ROOT / "README.md", pkg_dir / "README.md")
    shutil.copy2(ROOT / "requirements.txt", pkg_dir / "requirements.txt")
    shutil.copytree(ROOT / "references", pkg_dir / "references")

    zip_path = DIST / "math-gate-Trae.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file in pkg_dir.rglob("*"):
            if "__pycache__" in file.parts:
                continue
            arcname = file.relative_to(DIST)
            zf.write(file, arcname)

    shutil.rmtree(pkg_dir)
    print(f"✅ Trae package: {zip_path}")


def main():
    print("Building math-gate release packages...")
    clean_dist()
    build_claude_package()
    build_codex_package()
    build_trae_package()
    print("\nDone! Packages in dist/")


if __name__ == "__main__":
    main()
