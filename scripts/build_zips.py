#!/usr/bin/env python3
"""Build one zip for claude.ai (Settings > Capabilities > Skills).

Usage:
  python3 scripts/build_zips.py

Output: dist/claude-ai/we-brand.zip, which holds:
  we-brand/SKILL.md      the help-me / im-lost / list-skills router (from web/SKILL.md)
  we-brand/catalog.tsv   the skill index
  we-brand/skills/...    every skill, read by the router when it runs one
"""
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "we-brand"
SKILLS = PLUGIN / "skills"
OUT = ROOT / "dist" / "claude-ai" / "we-brand.zip"
# these are folded into web/SKILL.md, so they are not shipped twice
ROUTERS = {"help-me", "im-lost", "list-skills"}


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.write(ROOT / "web" / "SKILL.md", "we-brand/SKILL.md")
        z.write(PLUGIN / "catalog.tsv", "we-brand/catalog.tsv")
        for skill_dir in sorted(p for p in SKILLS.iterdir() if p.is_dir() and p.name not in ROUTERS):
            for f in sorted(skill_dir.rglob("*")):
                if not f.is_file():
                    continue
                arc = f"we-brand/skills/{skill_dir.name}/{f.relative_to(skill_dir).as_posix()}"
                if f == skill_dir / "SKILL.md":
                    # the plugin-only flag means nothing inside a claude.ai skill folder
                    text = re.sub(r"^disable-model-invocation:.*\n", "", f.read_text(encoding="utf-8"), count=1, flags=re.M)
                    z.writestr(arc, text)
                else:
                    z.write(f, arc)
            count += 1
    size_mb = OUT.stat().st_size / 1048576
    print(f"built {OUT} with {count} skills, {size_mb:.1f} MB")


if __name__ == "__main__":
    main()
