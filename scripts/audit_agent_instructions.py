#!/usr/bin/env python3
"""Repository Agent instruction & skill consistency auditor (stdlib only).

Checks active instruction files, Claude skills, startup scripts, and read-only
permission configuration for drift against repository code facts.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

ACTIVE_INSTRUCTION_FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    ".claude-instructions",
    "DEVELOPMENT_KICKOFF.md",
    "HOW_TO_ENSURE_CONSISTENCY.md",
    "frontend/README.md",
    "开发文档/CLAUDE.md",
    ".claude/AVAILABLE_SKILLS_LIST.md",
    ".claude/skills/SKILLS_ROADMAP.md",
    ".claude/skills/REFACTORING_COMPLETE.md",
    ".claude/skills/.memory/README.md",
    ".claude/skills/.memory/EXAMPLE_USAGE.md",
]

STARTUP_SCRIPTS = [
    "start_server.sh",
    "start_server.bat",
    "scripts/dev_full.sh",
]

STALE_DOC_REFS = [
    "docs/README_FOR_DEVELOPERS.md",
    "docs/PRD.md",
    "docs/DESIGN_SYSTEM.md",
    "docs/MIGRATION_GUIDE.md",
]

DISALLOWED_PATTERNS: list[tuple[str, str]] = [
    (r"\bfrom\s+skill_refactor\s+import\b", "引用了仓库中不存在的 Python 模块 skill_refactor"),
    (r"\bfrom\s+skill_orchestrator\s+import\b", "引用了仓库中不存在的 Python 模块 skill_orchestrator"),
    (r"AUTONOMOUS INTELLIGENT AGENT", "残留夸大的自主智能体固定角色描述"),
    (r"要我现在提交这个文件到Git吗", "残留一次性聊天提示文本"),
    (r"localhost:5000\b", "后端端口漂移：backend/api_server.py 默认监听 5001"),
    (r"lsof -i :5000\b", "后端端口漂移：backend/api_server.py 默认监听 5001"),
    (r"/api/kpi\?", "接口路径漂移：实际接口为 POST /api/kpi-windows"),
]

BROAD_PERMISSION_PATTERNS = [
    "Bash(git push:",
    "Bash(sudo ",
    "Bash(kill:",
    "Bash(bash:",
    "Bash(chmod:",
    "Bash(xargs:",
]


def parse_frontmatter(text: str) -> dict[str, str]:
    """Parse minimal YAML frontmatter from a SKILL.md document."""
    match = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.DOTALL)
    if not match:
        return {}
    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            result[key.strip()] = val.strip()
    return result


def find_broken_links(file_path: Path, repo_root: Path) -> list[dict[str, Any]]:
    """Find broken relative Markdown links in a file."""
    broken: list[dict[str, Any]] = []
    text = file_path.read_text(encoding="utf-8", errors="ignore")
    for lineno, line in enumerate(text.splitlines(), 1):
        for match in re.finditer(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)\s]*)?\)", line):
            target = match.group(1)
            if target.startswith(("http://", "https://", "mailto:", "file://")):
                continue
            resolved = (file_path.parent / target).resolve()
            if not resolved.exists():
                broken.append(
                    {
                        "file": str(file_path.relative_to(repo_root)),
                        "line": lineno,
                        "target": target,
                    }
                )
    return broken


def discover_active_skills(repo_root: Path) -> list[Path]:
    """Discover direct child skill directories under .claude/skills (excluding _archive and hidden dirs)."""
    skills_root = repo_root / ".claude" / "skills"
    if not skills_root.exists():
        return []
    skills: list[Path] = []
    for child in sorted(skills_root.iterdir()):
        if not child.is_dir():
            continue
        if child.name.startswith((".", "_")):
            continue
        skill_md = child / "SKILL.md"
        if skill_md.exists():
            skills.append(skill_md)
    return skills


def audit_repository(repo_root: Path) -> dict[str, Any]:
    """Run all static checks on a repository root and return structured findings."""
    repo_root = repo_root.resolve()
    errors: list[str] = []
    warnings: list[str] = []

    # 1. Required root instruction entrypoints
    for required in ("AGENTS.md", "CLAUDE.md"):
        if not (repo_root / required).exists():
            errors.append(f"缺少仓级常驻入口文件: {required}")

    # 2. Check active instruction files
    checked_files: list[Path] = []
    for rel in ACTIVE_INSTRUCTION_FILES:
        path = repo_root / rel
        if not path.exists():
            warnings.append(f"可选说明文件不存在: {rel}")
            continue
        checked_files.append(path)

    # 3. Discover and validate active skills
    active_skills = discover_active_skills(repo_root)
    for skill_md in active_skills:
        rel = str(skill_md.relative_to(repo_root))
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
        fm = parse_frontmatter(text)
        if not fm.get("name") or not fm.get("description"):
            errors.append(f"{rel}: 缺少有效的 YAML frontmatter (name/description)")
        elif fm["name"] != skill_md.parent.name:
            errors.append(
                f"{rel}: frontmatter name ({fm['name']}) 与目录名 ({skill_md.parent.name}) 不一致"
            )
        checked_files.append(skill_md)

        # Also check companion markdown files in the same skill dir
        for sibling in sorted(skill_md.parent.glob("*.md")):
            if sibling != skill_md:
                checked_files.append(sibling)

    # 4. Check broken links, stale doc references, and disallowed patterns
    seen: set[Path] = set()
    for path in checked_files:
        if path in seen:
            continue
        seen.add(path)
        rel = str(path.relative_to(repo_root))
        text = path.read_text(encoding="utf-8", errors="ignore")

        for item in find_broken_links(path, repo_root):
            errors.append(f"{item['file']}:{item['line']}: 断链 -> {item['target']}")

        for stale in STALE_DOC_REFS:
            if stale in text:
                errors.append(f"{rel}: 引用了已归档/不存在的旧文档路径 {stale}")

        for pattern, reason in DISALLOWED_PATTERNS:
            if re.search(pattern, text):
                errors.append(f"{rel}: {reason} (命中 {pattern})")

    # 5. Check startup scripts for stale default port 5000
    for rel in STARTUP_SCRIPTS:
        script_path = repo_root / rel
        if not script_path.exists():
            continue
        text = script_path.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"localhost:5000\b", text):
            errors.append(f"{rel}: 启动提示仍硬编码 localhost:5000（实际默认端口 5001）")

    # 6. Read-only audit of .claude/settings.local.json permissions (never mutate)
    settings_path = repo_root / ".claude" / "settings.local.json"
    broad_permissions: list[str] = []
    if settings_path.exists():
        try:
            settings_data = json.loads(settings_path.read_text(encoding="utf-8"))
            allow_list = settings_data.get("permissions", {}).get("allow", [])
            for entry in allow_list:
                if any(entry.startswith(prefix) for prefix in BROAD_PERMISSION_PATTERNS):
                    broad_permissions.append(entry)
            if broad_permissions:
                warnings.append(
                    ".claude/settings.local.json 包含高风险宽泛放行权限（需单项授权后收紧）: "
                    + ", ".join(broad_permissions)
                )
        except json.JSONDecodeError as exc:
            errors.append(f".claude/settings.local.json JSON 解析失败: {exc}")

    # 7. Check archived skills isolation note
    archive_dir = repo_root / ".claude" / "skills" / "_archive"
    archived_skills = (
        sorted(str(p.relative_to(repo_root)) for p in archive_dir.rglob("SKILL.md"))
        if archive_dir.exists()
        else []
    )

    return {
        "repo_root": str(repo_root),
        "active_skill_count": len(active_skills),
        "archived_skill_files": archived_skills,
        "checked_file_count": len(seen),
        "errors": errors,
        "warnings": warnings,
        "broad_permissions": broad_permissions,
        "passed": len(errors) == 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit repository Agent instructions and skills.")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parent.parent),
        help="Repository root directory to audit (default: current repo root)",
    )
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    result = audit_repository(Path(args.root))
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Repo Root: {result['repo_root']}")
        print(
            f"Checked Files: {result['checked_file_count']} | "
            f"Active Skills: {result['active_skill_count']} | "
            f"Archived Skills (isolated): {len(result['archived_skill_files'])}"
        )
        if result["errors"]:
            print(f"\nERRORS ({len(result['errors'])}):")
            for err in result["errors"]:
                print(f"  - {err}")
        else:
            print("\nERRORS: 0")
        if result["warnings"]:
            print(f"\nWARNINGS ({len(result['warnings'])}):")
            for warn in result["warnings"]:
                print(f"  - {warn}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
