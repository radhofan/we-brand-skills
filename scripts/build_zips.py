#!/usr/bin/env python3
"""Build one zip for claude.ai (Plugins > Upload a plugin).

Usage:
  python3 scripts/build_zips.py

Output: dist/claude-ai/we-brand.zip, a plugin that holds:
  .claude-plugin/plugin.json
  skills/we-brand/SKILL.md      help me / I'm lost / list skills router (from web/SKILL.md)
  skills/we-brand/catalog.tsv   the skill index
  library/<name>/...            every skill, read by the router when it runs one

claude.ai checks each skill against a 30 MB limit, so the library sits outside
skills/ instead of inside the router skill.
"""
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "we-brand"
SKILLS = PLUGIN / "skills"
OUT = ROOT / "dist" / "claude-ai" / "we-brand.zip"
# these are folded into web/SKILL.md, so they are not shipped twice
ROUTERS = {"help-me", "im-lost", "list-skills"}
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


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest["description"] = "7,000+ business skills with one router skill: say \"help me\", \"I'm lost\" or \"list skills\"."
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(".claude-plugin/plugin.json", json.dumps(manifest, indent=2) + "\n")
        z.write(ROOT / "web" / "SKILL.md", "skills/we-brand/SKILL.md")
        z.write(PLUGIN / "catalog.tsv", "skills/we-brand/catalog.tsv")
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
