#!/usr/bin/env python3
"""Build one zip per skill for upload to claude.ai (Settings > Capabilities > Skills).

Usage:
  python3 scripts/build_zips.py                       # every skill
  python3 scripts/build_zips.py --only help-me im-lost list-skills
  python3 scripts/build_zips.py --category marketing  # one category

Output: dist/claude-ai/<category>/<skill-name>.zip
Each zip holds <skill-name>/SKILL.md plus the skill's other files.
"""
import argparse
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "we-brand"
SKILLS = PLUGIN / "skills"
OUT = ROOT / "dist" / "claude-ai"
ROUTERS = {"help-me", "im-lost", "list-skills"}

WEB_ROUTER_NOTE = """

## On claude.ai

On claude.ai each skill is a separate upload, so there is no `ROOT/skills/` folder.
- The catalog is `catalog.tsv` in this skill's own folder. Use it wherever these steps say `ROOT/catalog.tsv`.
- To run a skill you picked, invoke it by name if it is installed. If it is not installed, tell the user its name so they can upload `<name>.zip`, then help with the task directly.
"""


def web_skill_md(text, is_router):
    # claude.ai has no router-only mode, so vendored skills must stay invocable there
    text = re.sub(r"^disable-model-invocation:.*\n", "", text, count=1, flags=re.M)
    if is_router:
        text = text.rstrip() + WEB_ROUTER_NOTE
    return text


def build(name, category):
    src = SKILLS / name
    dest = OUT / category / f"{name}.zip"
    dest.parent.mkdir(parents=True, exist_ok=True)
    is_router = name in ROUTERS
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.rglob("*")):
            if not f.is_file():
                continue
            arc = f"{name}/{f.relative_to(src).as_posix()}"
            if f == src / "SKILL.md":
                z.writestr(arc, web_skill_md(f.read_text(encoding="utf-8"), is_router))
            else:
                z.write(f, arc)
        if is_router:
            z.write(PLUGIN / "catalog.tsv", f"{name}/catalog.tsv")
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="skill names to build")
    ap.add_argument("--category", help="build only this category")
    a = ap.parse_args()

    catalog = json.loads((PLUGIN / "catalog.json").read_text(encoding="utf-8"))
    entries = [(e["name"], e["category"]) for e in catalog] + [(r, "_start-here") for r in sorted(ROUTERS)]
    if a.only:
        entries = [e for e in entries if e[0] in set(a.only)]
    if a.category:
        entries = [e for e in entries if e[1] == a.category]

    for name, cat in entries:
        build(name, cat)
    print(f"built {len(entries)} zips in {OUT}")


if __name__ == "__main__":
    main()
