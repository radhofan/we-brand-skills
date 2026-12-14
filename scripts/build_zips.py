#!/usr/bin/env python3
"""Build one zip for claude.ai (Plugins > Upload a plugin).

Usage:
  python3 scripts/build_zips.py

Output: dist/claude-ai/we-brand.zip, a plugin with the same layout as the
Claude Code plugin, so every skill is its own slash command on claude.ai too:
  .claude-plugin/plugin.json
  catalog.tsv                  the skill index the routers search
  skills/help-me/ im-lost/ list-skills/   router skills
  skills/<name>/...            every library skill, runnable as /<name>
"""
import json
import re
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "we-brand"
SKILLS = PLUGIN / "skills"
OUT = ROOT / "dist" / "claude-ai" / "we-brand.zip"
ROUTERS = {"help-me", "im-lost", "list-skills"}
# claude.ai caps skill descriptions at 200 characters
DESC_LIMIT = 200
WEB_DESCRIPTIONS = {
    "help-me": "Finds and runs the right skill from the we-brand library of 7,000+ business skills. Use when the user says \"help me\" or asks which skill fits a task.",
    "im-lost": "Asks up to 3 quick questions, then picks and runs a we-brand skill. Use when the user is lost, unsure where to start, or vague.",
    "list-skills": "Lists we-brand library skills by category or keyword. Use when the user asks what skills exist or wants to browse them.",
}
# claude.ai rejects zips with more than 20,000 files. These are never read when a
# skill runs (licenses, benchmark output, eval and test fixtures, repo housekeeping),
# so leaving them out keeps every skill working while staying under the cap.
MAX_FILES = 20000
# .claude-plugin / plugin.json: claude.ai's uploader demands exactly one plugin manifest per zip,
# and some vendored skills ship their own.
SKIP_DIRS = {"benchmarks", "evals", "tests", "test", "__pycache__", "node_modules", ".claude-plugin"}
SKIP_FILES = re.compile(r"^(licen[cs]e.*|changelog.*|\.gitkeep|\.gitignore|\.ds_store|package-lock\.json|plugin\.json|marketplace\.json|.*\.plugin)$", re.I)
FIND_CATALOG = "`find / -name catalog.tsv -not -path '/proc/*' 2>/dev/null` and use the one whose folder also holds `skills/help-me/`"


def wanted(f, skill_dir):
    rel = f.relative_to(skill_dir)
    if any(part in SKIP_DIRS for part in rel.parts[:-1]):
        return False
    return not SKIP_FILES.match(f.name)


def split(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    return yaml.safe_load(m.group(1)), m.group(2)


def join(meta, body):
    fm = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100000).strip()
    return f"---\n{fm}\n---\n{body}"


def short(desc):
    # skill descriptions may not contain XML-like tags
    desc = " ".join(str(desc).replace("<", "").replace(">", "").split())
    if len(desc) <= DESC_LIMIT:
        return desc
    cut = desc[: DESC_LIMIT - 1].rsplit(" ", 1)[0].rstrip(",;:-")
    return cut + "…"


def web_router(name):
    """Adapt a Claude Code router skill for claude.ai."""
    meta, body = split((SKILLS / name / "SKILL.md").read_text(encoding="utf-8"))
    meta["description"] = WEB_DESCRIPTIONS[name]
    body = re.sub(r"`find ~/.claude/plugins -path '\*we-brand/catalog.tsv' 2>/dev/null \| head -1`", FIND_CATALOG, body)
    return join(meta, body.replace("/we-brand:", "/"))


def web_skill(path):
    """Fit a library skill's frontmatter to claude.ai's limits."""
    meta, body = split(path.read_text(encoding="utf-8"))
    meta["description"] = short(meta.get("description", ""))
    return join(meta, body)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest["description"] = "7,000+ business skills. Start with /help-me, /im-lost or /list-skills."
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(".claude-plugin/plugin.json", json.dumps(manifest, indent=2) + "\n")
        z.write(PLUGIN / "catalog.tsv", "catalog.tsv")
        for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
            for f in sorted(skill_dir.rglob("*")):
                if not f.is_file() or not wanted(f, skill_dir):
                    continue
                arc = f"skills/{skill_dir.name}/{f.relative_to(skill_dir).as_posix()}"
                if f == skill_dir / "SKILL.md":
                    z.writestr(arc, web_router(skill_dir.name) if skill_dir.name in ROUTERS else web_skill(f))
                else:
                    z.write(f, arc)
            count += 1
        files = len(z.namelist())
    size_mb = OUT.stat().st_size / 1048576
    print(f"built {OUT} with {count} skills, {files} files, {size_mb:.1f} MB")
    if files > MAX_FILES:
        raise SystemExit(f"!! {files} files is over the claude.ai limit of {MAX_FILES}")


if __name__ == "__main__":
    main()
