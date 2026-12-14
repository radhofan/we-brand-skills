#!/usr/bin/env python3
"""Build one zip for claude.ai (Customize > Plugins > Upload a plugin).

Usage:
  python3 scripts/build_zips.py

Output: dist/claude-ai/we-brand.zip, a plugin with the same layout as the
Claude Code plugin, so every skill is its own slash command on claude.ai too:
  .claude-plugin/plugin.json
  catalog.tsv                            the skill index the routers search
  skills/help-me/ im-lost/ list-skills/  router skills
  skills/<name>/...                      every library skill, runnable as /<name>

The upload rules it applies come from the Plugins API "Upload requirements"
(platform.claude.com/docs/en/manage-claude/plugins-api):
  - every SKILL.md, nested ones included, needs frontmatter `name` (lowercase
    letters, digits, hyphens, max 64) and `description`, with no XML tags,
    and no two skills may share a name
  - paths use only letters, digits, spaces and _ . - / ( ) ,
  - path depth max 12, path length max 472, names max 255
  - no nested .zip files, no symlinks
"""
import json
import re
import shutil
import time
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "we-brand"
SKILLS = PLUGIN / "skills"
OUT = ROOT / "dist" / "claude-ai" / "we-brand.zip"
# The same plugin, unzipped and committed, so claude.ai can add this repo as a
# marketplace (Customize > Plugins > Add marketplace) and sync it from GitHub
# instead of re-uploading the zip. Listed in .claude-plugin/marketplace.json.
CHAT = ROOT / "chat" / "we-brand-chat"
CHAT_NAME = "we-brand-chat"
ROUTERS = {"help-me", "im-lost", "list-skills", "add-skill"}
# claude.ai's skill form caps descriptions at 200 characters
DESC_LIMIT = 200
WEB_DESCRIPTIONS = {
    "help-me": "Finds and runs the right skill from the we-brand library of {count} business skills. Use when the user says \"help me\" or asks which skill fits a task.",
    "im-lost": "Asks up to 3 quick questions, then picks and runs a we-brand skill. Use when the user is lost, unsure where to start, or vague.",
    "add-skill": "Adds a new skill to the we-brand library for the whole team: interviews the user, writes it, and gives a pre-filled link that publishes it. Use when asked to add or create a skill.",
    "list-skills": "Explains the we-brand library of {count} skills: a table of categories with counts and examples, or skills by keyword. Use when asked what we-brand is or what skills exist.",
}
# The 20,000-file cap is enforced by the upload form itself. Files never read when a
# skill runs (licenses, benchmark output, eval and test fixtures, repo housekeeping)
# are left out to stay under it.
MAX_FILES = 20000
# claude.ai: "The limit is 5,000" skills per plugin, nested SKILL.md files included.
# web-exclude.txt lists the developer-only skills left out to stay under it.
MAX_SKILLS = 5000
EXCLUDE_FILE = ROOT / "web-exclude.txt"
MAX_BYTES = 200 * 1000 * 1000
# .claude-plugin / plugin.json: the uploader demands exactly one plugin manifest per zip,
# and some vendored skills ship their own. .zip: nested archives are rejected.
SKIP_DIRS = {"benchmarks", "evals", "tests", "test", "__pycache__", "node_modules", ".claude-plugin"}
SKIP_FILES = re.compile(r"^(licen[cs]e.*|changelog.*|\.gitkeep|\.gitignore|\.ds_store|package-lock\.json|plugin\.json|marketplace\.json|.*\.plugin|.*\.zip)$", re.I)
FIND_CATALOG = "`find / -name catalog.tsv -not -path '/proc/*' 2>/dev/null` and use the one whose folder also holds `skills/help-me/`"
TEXT_EXT = {".md", ".txt", ".py", ".js", ".mjs", ".ts", ".tsx", ".json", ".yaml", ".yml", ".sh", ".html", ".css", ".csv", ".toml"}


def wanted(rel):
    parts = rel.split("/")
    if any(p in SKIP_DIRS for p in parts[:-1]):
        return False
    return not SKIP_FILES.match(parts[-1])


def safe_part(part):
    # letters of any alphabet are allowed; everything else outside the set becomes "-"
    return "".join(ch if (ch.isalnum() or ch in " _.-(),") else "-" for ch in part)


def split(text):
    m = re.match(r"^﻿?---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    try:
        meta = yaml.safe_load(m.group(1))
    except yaml.YAMLError:
        meta = None
    return (meta if isinstance(meta, dict) else {}), m.group(2)


def join(meta, body):
    fm = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100000).strip()
    return f"---\n{fm}\n---\n{body}"


def short(desc):
    # descriptions may not contain XML-like tags
    desc = " ".join(str(desc).replace("<", "").replace(">", "").split())
    if len(desc) <= DESC_LIMIT:
        return desc
    return desc[: DESC_LIMIT - 1].rsplit(" ", 1)[0].rstrip(",;:-") + "…"


def slug(s, limit=64):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    s = s.replace("claude", "cld").replace("anthropic", "anthr")
    return s[:limit].strip("-") or "skill"


WEB_OVERVIEW = """

## How to answer "what is we-brand?" on claude.ai

When the user asks what we-brand is, what skills it has, or anything about the library as a whole, answer with the **no-argument overview** from the steps above, built from `catalog.tsv`, never from the skills listed in this chat's context. Those are only the 3 router skills; the rest of the library is hidden from that list on purpose.

1. One sentence: we-brand is a library of {count} business skills (the exact number is the row count of `catalog.tsv` minus the header), started with `/help-me`, `/im-lost` or `/list-skills`.
2. A table with one row per category, sorted by count: category, number of skills, and a few words on typical uses drawn from that category's skill descriptions.
3. Close with how to use it: `/help-me <task>`, `/im-lost`, `/list-skills <category or keyword>`, or type `/` and a skill name to run it directly. To add a skill for the whole team, use `/add-skill`.
"""

WEB_RUN_NOTE = """

## On claude.ai

Every skill in the catalog is also its own slash command here. To run the one you picked, invoke it by name (`/<name>`) if you can. Otherwise read `ROOT/skills/<name>/SKILL.md` as described above. If `ROOT` isn't known, find it with `find / -path '*/skills/<name>/SKILL.md' -not -path '/proc/*' 2>/dev/null | head -1` and treat that file's folder as the skill's base directory.
"""


def web_router(name, count):
    """Adapt a Claude Code router skill for claude.ai."""
    meta, body = split((SKILLS / name / "SKILL.md").read_text(encoding="utf-8"))
    meta["description"] = WEB_DESCRIPTIONS[name].format(count=count)
    body = re.sub(r"`find ~/.claude/plugins -path '\*we-brand/catalog.tsv' 2>/dev/null \| head -1`", FIND_CATALOG, body)
    body = body.replace("/we-brand:", "/").replace("6,300+", count).rstrip()
    if name == "list-skills":
        body += WEB_OVERVIEW.format(count=count)
    if name != "add-skill":
        body += WEB_RUN_NOTE
    return join(meta, body)


def web_skill_md(text, name):
    """Make a SKILL.md pass claude.ai's frontmatter rules."""
    meta, body = split(text)
    if not meta.get("description"):
        first = next((l.strip("# ").strip() for l in body.splitlines() if l.strip()), name)
        meta["description"] = first
    meta["name"] = name
    meta["description"] = short(meta["description"])
    ordered = {"name": meta.pop("name"), "description": meta.pop("description")}
    ordered.update(meta)
    return join(ordered, body)


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for old in OUT.parent.glob("*.zip"):
        old.unlink()
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    exclude_preview = {l.strip() for l in EXCLUDE_FILE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    n_lib = sum(1 for d in SKILLS.iterdir() if d.is_dir() and d.name not in exclude_preview and d.name not in ROUTERS)
    count = f"{n_lib // 100 * 100:,}+"  # e.g. "4,900+"
    manifest["description"] = f"{count} business skills. Start with /help-me, /im-lost or /list-skills."
    exclude = {l.strip() for l in EXCLUDE_FILE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}
    skill_dirs = sorted(d for d in SKILLS.iterdir() if d.is_dir() and d.name not in exclude)
    used = {d.name for d in skill_dirs}
    # the routers search this, so it must only list skills that are in the zip
    tsv = (PLUGIN / "catalog.tsv").read_text(encoding="utf-8").splitlines()
    catalog = "\n".join([tsv[0]] + [l for l in tsv[1:] if l.split("\t", 1)[0] not in exclude]) + "\n"
    renamed = fixed_nested = 0
    raw = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(".claude-plugin/plugin.json", json.dumps(manifest, indent=2) + "\n")
        z.writestr("catalog.tsv", catalog)
        for skill_dir in skill_dirs:
            files = [f for f in sorted(skill_dir.rglob("*")) if f.is_file() and not f.is_symlink()]
            files = [f for f in files if wanted(f.relative_to(skill_dir).as_posix())]
            # rename paths with characters outside the allowed set, and fix references to them
            new_rel = {}
            for f in files:
                rel = f.relative_to(skill_dir).as_posix()
                safe = "/".join(safe_part(p) for p in rel.split("/"))
                new_rel[f] = safe
                if safe != rel:
                    renamed += 1
            swaps = {f.name: Path(new_rel[f]).name for f in files if f.name != Path(new_rel[f]).name}
            for f in files:
                rel = new_rel[f]
                arc = f"skills/{skill_dir.name}/{rel}"
                if rel == "SKILL.md":
                    text = web_router(skill_dir.name, count) if skill_dir.name in ROUTERS else web_skill_md(f.read_text(encoding="utf-8", errors="replace"), skill_dir.name)
                elif f.name == "SKILL.md":
                    # nested skills are validated too: give each a valid, unique name
                    sub = slug(f"{skill_dir.name}-{Path(rel).parent.as_posix()}")
                    name, i = sub, 2
                    while name in used:
                        name = f"{sub[:60]}-{i}"
                        i += 1
                    used.add(name)
                    text = web_skill_md(f.read_text(encoding="utf-8", errors="replace"), name)
                    # nested sub-skills are reference pages for their parent: keep them out of
                    # Claude's skill list, as the library skills are
                    text = text.replace("\n---\n", "\ndisable-model-invocation: true\n---\n", 1)
                    fixed_nested += 1
                elif swaps and f.suffix.lower() in TEXT_EXT:
                    text = f.read_text(encoding="utf-8", errors="replace")
                else:
                    text = None
                if text is not None:
                    for old, new in swaps.items():
                        text = text.replace(old, new)
                    data = text.encode("utf-8")
                    z.writestr(arc, data)
                    raw += len(data)
                else:
                    z.write(f, arc)
                    raw += f.stat().st_size
        names = z.namelist()
    problems = [n for n in names if len(n) > 472 or n.count("/") + 1 > 12 or any(len(p) > 255 for p in n.split("/"))]
    skill_count = sum(1 for n in names if n.endswith("/SKILL.md"))
    print(f"built {OUT}: {skill_count} skills incl. nested ({len(exclude)} excluded), {len(names)} files, {raw / 1048576:.1f} MB uncompressed, "
          f"{OUT.stat().st_size / 1048576:.1f} MB zipped; renamed {renamed} paths, fixed {fixed_nested} nested skills")
    if problems or len(names) > MAX_FILES or raw > MAX_BYTES or skill_count > MAX_SKILLS:
        raise SystemExit(f"!! over limits: {len(problems)} bad paths, {len(names)} files, {raw} bytes, {skill_count} skills")
    # unzipped copy for marketplace sync; a new version each build so synced installs update
    if CHAT.exists():
        shutil.rmtree(CHAT)
    with zipfile.ZipFile(OUT) as z:
        z.extractall(CHAT)
    manifest["name"] = CHAT_NAME
    # UTC, so builds here and in GitHub Actions always count up; 2.x outranks the old local-time 1.x
    manifest["version"] = time.strftime("2.%Y%m%d.%H%M%S", time.gmtime())
    (CHAT / ".claude-plugin" / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {CHAT.relative_to(ROOT)} version {manifest['version']}")


if __name__ == "__main__":
    main()
