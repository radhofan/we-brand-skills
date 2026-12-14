#!/usr/bin/env python3
"""Add or update a team skill, then refresh the plugin and its catalogs.

Usage:
  ISSUE_BODY="..." python3 scripts/add_team_skill.py   # from the "Add a skill" issue form
  SKILL_JSON='{"name": ...}' python3 scripts/add_team_skill.py   # from the Google form
                                                       # (repository_dispatch payload)
  python3 scripts/add_team_skill.py --sync-only         # after editing team-skills/ by hand

The issue form body has one "### <label>" section per field:
  Skill name, Category, When to use it, Instructions.
The skill is written to team-skills/<name>/SKILL.md (an existing team skill with the
same name is replaced; a name used by a library skill is refused) and copied into plugins/we-brand/skills/. Run
scripts/build_zips.py afterwards to refresh the claude.ai plugin.
"""
import argparse
import json
import os
import re
import shutil
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vendor  # noqa: E402

FIELDS = {"Skill name": "name", "Category": "category", "When to use it": "description", "Instructions": "instructions"}


def fail(msg):
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"error={msg}\n")
    raise SystemExit(f"!! {msg}")


def parse_issue(body):
    values, current = {}, None
    for line in body.replace("\r\n", "\n").split("\n"):
        m = re.match(r"^### (.+?)\s*$", line)
        if m and m.group(1) in FIELDS:
            current = FIELDS[m.group(1)]
            values[current] = []
        elif current:
            values[current].append(line)
    values = {k: "\n".join(v).strip() for k, v in values.items()}
    return {k: ("" if v == "_No response_" else v) for k, v in values.items()}


def write_skill(v):
    raw = v.get("name", "").strip().lower()
    name = vendor.slug(raw)
    if not re.search(r"[a-z0-9]", raw):
        fail("Skill name is empty. Use a few words, like 'weekly sales recap'.")
    desc = " ".join(v.get("description", "").split()).replace("<", "").replace(">", "")
    if len(desc) < 10:
        fail("'When to use it' is too short. Say what the skill does and when to use it.")
    body = v.get("instructions", "").strip()
    fm_raw, rest = vendor.split_frontmatter(body)
    if fm_raw is not None:
        body = rest.strip()  # a full SKILL.md was pasted: keep only its body
    body = re.sub(r"^```(?:markdown|md)?\n(.*)\n```$", r"\1", body, flags=re.S).strip()
    if len(body) < 20:
        fail("'Instructions' is too short. Write the steps Claude should follow.")
    category = v.get("category", "").strip().lower()
    valid = {c for c, _ in vendor.CATEGORIES} | {"other"}
    team = {e["name"] for e in json.loads((vendor.PLUGIN / "catalog.json").read_text(encoding="utf-8")) if e["source"] == "team"}
    if name in vendor.ROUTERS or ((vendor.SKILLS / name).exists() and name not in team):
        fail(f"The name '{name}' is already used by a library skill. Pick another name.")
    meta = {"name": name, "description": desc[:1024]}
    if category in valid:
        meta["category"] = category
    out = vendor.TEAM / name
    out.mkdir(parents=True, exist_ok=True)
    fm = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100000)
    (out / "SKILL.md").write_text(f"---\n{fm}---\n\n{body}\n", encoding="utf-8")
    return name


def sync():
    entries = json.loads((vendor.PLUGIN / "catalog.json").read_text(encoding="utf-8"))
    catalog = [e for e in entries if e["source"] != "team"]
    for e in entries:
        if e["source"] == "team" and (vendor.SKILLS / e["name"]).exists():
            shutil.rmtree(vendor.SKILLS / e["name"])
    print(f"team skills: {vendor.add_team(catalog)}")
    vendor.write_catalogs(catalog)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sync-only", action="store_true")
    a = ap.parse_args()
    if not a.sync_only:
        payload = os.environ.get("SKILL_JSON", "").strip()
        values = json.loads(payload) if payload and payload != "null" else parse_issue(os.environ.get("ISSUE_BODY", ""))
        name = write_skill({k: str(v) for k, v in values.items() if v is not None})
        print(f"wrote team-skills/{name}/SKILL.md")
        out = os.environ.get("GITHUB_OUTPUT")
        if out:
            with open(out, "a", encoding="utf-8") as f:
                f.write(f"name={name}\n")
    sync()
