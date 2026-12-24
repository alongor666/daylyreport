---
name: skill-refactor
description: Audit and refine repository Agent instructions and .claude/skills files. Use when checking skill frontmatter, fixing broken links or port/path drift, eliminating contradictory or overly rigid process rules, or verifying instruction-code alignment.
allowed-tools: Read, Glob, Grep, Bash
---

# Skill Refactor & Instruction Audit

Audit `.claude/skills/` and repository-level Agent instruction files (`AGENTS.md`, `CLAUDE.md`, `开发文档/CLAUDE.md`, startup scripts) against actual repository code and observable checks.

## When to Activate

- Auditing or cleaning up `.claude/skills/*/SKILL.md` or root instruction files
- Checking for broken relative links, stale port/path/API references, or contradictory rules
- Verifying that low-frequency guidance lives in on-demand skills with clear fallback rules when an entry is missing

## Audit Workflow

### 1. Run the Executable Validator

Run the repository's stdlib validator first to inspect live state instead of relying on static snapshots:

```bash
python3 scripts/audit_agent_instructions.py
```

The validator checks:
- Presence and alignment of `AGENTS.md` and `CLAUDE.md`
- Valid YAML frontmatter (`name`, `description`) and folder-name alignment across active `.claude/skills/*/SKILL.md` (explicitly excluding `.claude/skills/_archive/`)
- Broken relative Markdown links across active instruction and skill files
- Known code-vs-doc drift (default backend port `5001`, default Vite port `3000`, `GET /api/health` / `POST /api/kpi-windows`, non-existent module imports)
- Overly broad permission entries in `.claude/settings.local.json` (reported as read-only warnings; never auto-edited without explicit authorization)

### 2. Inspect Actual Source Code Before Editing

Verify any disputed path, port, route, or business rule directly against:
- `backend/api_server.py` (routes and `API_PORT`/`PORT`)
- `backend/data_processor.py` (file paths, deduplication, ratio masks)
- `frontend/vite.config.js` and `frontend/.env.example` (`VITE_PORT`, `VITE_API_TARGET`)
- `AGENTS.md` and `开发文档/CLAUDE.md`

### 3. Apply Minimal, Verifiable Refactors

- Keep every verified business rule, privacy boundary, authorization gate, and structured contract intact.
- Remove fixed personas, mechanical pre-read barriers, keyword-only intent classifiers, unimplemented pseudo-code, and unverified effectiveness claims.
- Do **not** use line count or section count alone as a success criterion; evaluate whether a rule prevents a real failure mode at reasonable cost.
- Do **not** modify `.claude/settings.local.json` or expand `allowed-tools` without explicit user authorization.
- Do **not** auto-write `.claude/skills/.memory/project_knowledge.json` unless explicitly requested by the user.

### 4. Re-Verify

```bash
python3 scripts/audit_agent_instructions.py
python3 -m unittest discover -s tests -v
```

If a linked file or script is missing during an audit, fall back to direct repository inspection and report both the missing entry and the alternative path used.

## Related Files

- [AGENTS.md](../../../AGENTS.md) - Single repository-level instruction source of truth
- [scripts/audit_agent_instructions.py](../../../scripts/audit_agent_instructions.py) - Executable instruction & skill validator
- [SKILLS_ROADMAP.md](../SKILLS_ROADMAP.md) - Active skill catalog
- [REFACTORING_COMPLETE.md](../REFACTORING_COMPLETE.md) - Historical refactoring notes
