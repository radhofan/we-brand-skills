#!/usr/bin/env python3
"""Build one zip for claude.ai (Plugins > Upload a plugin).

Usage:
  python3 scripts/build_zips.py

Output: dist/claude-ai/we-brand.zip, a plugin that holds:
  .claude-plugin/plugin.json
  skills/help-me/SKILL.md       router skills, shown in claude.ai as /help-me,
  skills/im-lost/SKILL.md       /im-lost and /list-skills (adapted from the
  skills/list-skills/SKILL.md   Claude Code plugin's router skills)
  library/catalog.tsv           the skill index
  library/<name>/...            every skill, read by the routers when they run one

claude.ai checks each skill against a 30 MB limit, so the library sits outside
skills/ instead of inside a router skill.
"""
import json
import re

import yaml
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "we-brand"
SKILLS = PLUGIN / "skills"
OUT = ROOT / "dist" / "claude-ai" / "we-brand.zip"
ROUTERS = {"help-me", "im-lost", "list-skills"}
# claude.ai caps skill descriptions at 200 characters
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


def wanted(f, skill_dir):
    rel = f.relative_to(skill_dir)
    if any(part in SKIP_DIRS for part in rel.parts[:-1]):
        return False
    return not SKIP_FILES.match(f.name)


def web_router(name):
    """Point a Claude Code router skill at the claude.ai plugin layout."""
    text = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    meta, body = yaml.safe_load(m.group(1)), m.group(2)
    meta["description"] = WEB_DESCRIPTIONS[name]
    body = body.replace("run the `im-lost` flow from `ROOT/skills/im-lost/SKILL.md` instead", "switch to the `/im-lost` skill instead")
    body = body.replace("ROOT/catalog.tsv", "ROOT/library/catalog.tsv").replace("ROOT/skills/", "ROOT/library/")
    body = re.sub(r"`find ~/.claude/plugins -path '\*we-brand/catalog.tsv' 2>/dev/null \| head -1`",
                  "`find / -path '*/library/catalog.tsv' -not -path '/proc/*' 2>/dev/null | head -1` (the plugin root is the folder above `library/`)", body)
    # library skills are not slash commands on claude.ai, so drop "type /we-brand:<name>" hints
    body = re.sub(r" ?[^.\n]*`/we-brand:<name>`[^.\n]*\.", "", body)
    body = re.sub(r"\n-[ \t]*\n", "\n", body).replace("/we-brand:", "/")
    fm = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100000).strip()
    return f"---\n{fm}\n---\n{body}"


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest["description"] = "7,000+ business skills. Start with /help-me, /im-lost or /list-skills."
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(".claude-plugin/plugin.json", json.dumps(manifest, indent=2) + "\n")
        for r in sorted(ROUTERS):
            z.writestr(f"skills/{r}/SKILL.md", web_router(r))
        z.write(PLUGIN / "catalog.tsv", "library/catalog.tsv")
        for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir() and p.name not in ROUTERS):
            for f in sorted(skill_dir.rglob("*")):
                if not f.is_file() or not wanted(f, skill_dir):
                    continue
                arc = f"library/{skill_dir.name}/{f.relative_to(skill_dir).as_posix()}"
                if f == skill_dir / "SKILL.md":
                    # the plugin-only flag means nothing outside skills/
                    text = re.sub(r"^disable-model-invocation:.*\n", "", f.read_text(encoding="utf-8"), count=1, flags=re.M)
                    z.writestr(arc, text)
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
