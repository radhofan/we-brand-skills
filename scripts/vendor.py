#!/usr/bin/env python3
"""Vendor every skill from sources.json into plugins/we-brand/skills/ and build the catalog.

Usage:
  python3 scripts/vendor.py --cache /path/to/clone-cache   # clones/updates sources, rebuilds skills
  python3 scripts/vendor.py --cache DIR --no-fetch          # rebuild from existing clones
  python3 scripts/vendor.py --recategorize                   # re-apply categories.json only

Each vendored skill is renamed to <source-id>-<skill-name> so overlapping skills
from different sources never collide. Router skills (help-me, im-lost, list-skills)
are kept as-is.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugins" / "we-brand"
SKILLS = PLUGIN / "skills"
ROUTERS = {"help-me", "im-lost", "list-skills", "add-skill"}
# Skills the team adds themselves (through the "Add a skill" issue form or by hand).
# Each folder is <name>/SKILL.md and is copied into the plugin like a vendored skill, under
# that name. A name already used by a vendored skill or a router is skipped.
TEAM = ROOT / "team-skills"
# remove.txt: skill names left out of the library everywhere, one per line
REMOVE_FILE = ROOT / "remove.txt"


def removed_names():
    if not REMOVE_FILE.exists():
        return set()
    return {l.strip() for l in REMOVE_FILE.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")}

# categories.json is the single source of truth for the fixed category list.
# "overrides" pins each existing skill to a category; keywords only sort new skills.
CATEGORIES_FILE = ROOT / "categories.json"
_CAT_DATA = json.loads(CATEGORIES_FILE.read_text(encoding="utf-8"))
CATEGORY_INFO = _CAT_DATA["categories"]
CATEGORIES = [(c["name"], c["keywords"]) for c in CATEGORY_INFO]
CATEGORY_NAMES = [c["name"] for c in CATEGORY_INFO]
OVERRIDES = _CAT_DATA.get("overrides", {})
FALLBACK_CATEGORY = "productivity"


def slug(s, limit=64):
    s = re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    # "claude" and "anthropic" are reserved in skill names, and claude.ai rejects them
    s = s.replace("claude", "cld").replace("anthropic", "anthr")
    return s[:limit].strip("-") or "skill"


def categorize(name, desc):
    if name in OVERRIDES:
        return OVERRIDES[name]
    # strip the "<source-id>-" prefix so source names don't skew the match
    name_words = re.findall(r"[a-z0-9&]+", name.split("-", 1)[-1])
    desc_words = re.findall(r"[a-z0-9&]+", desc.lower())
    name_text, desc_text = "-".join(name_words), "-".join(desc_words)

    def hits(kw, words, text):
        kw = kw.strip("-")
        if "-" in kw:
            return kw in text
        return any(w.startswith(kw) for w in words)

    best, score = FALLBACK_CATEGORY, 0
    for cat, kws in CATEGORIES:
        n = sum(3 for k in kws if hits(k, name_words, name_text)) + sum(1 for k in kws if hits(k, desc_words, desc_text))
        if n > score:
            best, score = cat, n
    return best


def split_frontmatter(text):
    m = re.match(r"^﻿?---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return None, text
    return m.group(1), m.group(2)


def parse_meta(fm_raw):
    if fm_raw is None:
        return {}
    try:
        data = yaml.safe_load(fm_raw)
        return data if isinstance(data, dict) else {}
    except yaml.YAMLError:
        meta = {}
        for key in ("name", "description"):
            mm = re.search(rf"^{key}:\s*(.+)$", fm_raw, re.M)
            if mm:
                meta[key] = mm.group(1).strip().strip("\"'")
        return meta


def first_paragraph(body):
    for block in re.split(r"\n\s*\n", body):
        line = " ".join(l.strip() for l in block.splitlines() if l.strip() and not l.strip().startswith("#"))
        if line:
            return line
    return ""


def clean_description(desc):
    """claude.ai rejects < and > in a skill description, so reword them instead of losing meaning."""
    desc = re.sub(r"<(/?[A-Za-z][\w.-]*)>", r"\1", desc)  # <Widget> -> Widget
    desc = desc.replace(">=", "≥").replace("<=", "≤").replace("->", "→").replace("<-", "←")
    desc = re.sub(r">\s*(?=[\d.])", "over ", desc)
    desc = re.sub(r"<\s*(?=[\d.])", "under ", desc)
    desc = re.sub(r"\s+>\s+", " over ", desc)
    desc = re.sub(r"\s+<\s+", " under ", desc)
    return desc.replace("<", "").replace(">", "")


def clean_nested(skill_dir):
    """Nested SKILL.md files keep their own frontmatter; only fix a description with < or >."""
    for f in skill_dir.rglob("SKILL.md"):
        if f.parent == skill_dir:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        fm_raw, body = split_frontmatter(text)
        meta = parse_meta(fm_raw)
        desc = meta.get("description")
        if isinstance(desc, str) and re.search("[<>]", desc):
            meta["description"] = clean_description(desc)
            fm = yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100000).strip()
            f.write_text(f"---\n{fm}\n---\n\n{body.lstrip()}", encoding="utf-8")


def rewrite_skill_md(text, new_name):
    fm_raw, body = split_frontmatter(text)
    meta = parse_meta(fm_raw)
    desc = meta.get("description")
    if not isinstance(desc, str) or not desc.strip():
        desc = first_paragraph(body) or new_name
    desc = clean_description(" ".join(desc.split()))[:1024]
    meta["name"] = new_name
    meta["description"] = desc
    # Thousands of skills overflow the model's skill listing, so vendored skills are
    # reached through the router skills (or typed directly as /we-brand:<name>).
    meta["disable-model-invocation"] = True
    meta.pop("user-invocable", None)
    ordered = {"name": meta.pop("name"), "description": meta.pop("description")}
    ordered.update(meta)
    try:
        fm = yaml.safe_dump(ordered, sort_keys=False, allow_unicode=True, width=100000).strip()
    except yaml.YAMLError:
        fm = yaml.safe_dump({k: ordered[k] for k in ("name", "description", "disable-model-invocation")}, sort_keys=False, allow_unicode=True, width=100000).strip()
    return f"---\n{fm}\n---\n\n{body.lstrip()}", desc


def fetch(src, cache):
    dest = cache / src["id"]
    url = f"https://github.com/{src['repo']}.git"
    if (dest / ".git").exists():
        subprocess.run(["git", "-C", str(dest), "pull", "-q", "--depth", "1"], check=False)
        return dest
    if src.get("sparse"):
        subprocess.run(["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse", url, str(dest)], check=True)
        subprocess.run(["git", "-C", str(dest), "sparse-checkout", "set", *src["roots"]], check=True)
    else:
        subprocess.run(["git", "clone", "-q", "--depth", "1", url, str(dest)], check=True)
    return dest


def candidates(repo_dir, src, excludes):
    roots = [repo_dir / r for r in src.get("roots", ["."])]
    found = []
    for root in roots:
        if not root.exists():
            continue
        pattern = "*.md" if src.get("mode") == "md" else "SKILL.md"
        for f in sorted(root.rglob(pattern)):
            rel = f.relative_to(repo_dir)
            if any(part in excludes for part in rel.parts[:-1]):
                continue
            if src.get("mode") == "md" and f.name.upper() in ("README.MD", "CHANGELOG.MD"):
                continue
            found.append(f)
    if src.get("mode") == "md":
        return [(f, None) for f in found]
    # keep outermost skill dirs only; nested SKILL.md files travel inside their parent
    dirs = sorted({f.parent for f in found}, key=lambda p: (len(p.parts), str(p)))
    outer = []
    for d in dirs:
        if not any(o in d.parents for o in outer):
            outer.append(d)
    return [(d / "SKILL.md", d) for d in outer]


def vendor(cache, fetch_sources):
    cfg = json.loads((ROOT / "sources.json").read_text())
    excludes = set(cfg["exclude_segments"])
    for child in SKILLS.iterdir() if SKILLS.exists() else []:
        if child.name not in ROUTERS:
            shutil.rmtree(child)
    SKILLS.mkdir(parents=True, exist_ok=True)

    catalog = []
    removed = removed_names()
    for src in cfg["sources"]:
        repo_dir = fetch(src, cache) if fetch_sources else cache / src["id"]
        if not repo_dir.exists():
            print(f"!! missing clone for {src['id']} at {repo_dir}", file=sys.stderr)
            continue
        used, hashes, count = set(), set(), 0
        for skill_md, skill_dir in candidates(repo_dir, src, excludes):
            text = skill_md.read_text(encoding="utf-8", errors="replace")
            digest = hashlib.sha1(text.encode()).hexdigest()
            if digest in hashes:
                continue  # identical mirror copy inside the same repo
            hashes.add(digest)
            fm_raw, _ = split_frontmatter(text)
            base_name = parse_meta(fm_raw).get("name")
            if not isinstance(base_name, str) or not base_name.strip():
                base_name = skill_dir.name if skill_dir else skill_md.stem
            name = slug(f"{src['id']}-{base_name}")
            if name in used:
                ctx = skill_dir.parent.parent.name if skill_dir else skill_md.parent.name
                name = slug(f"{src['id']}-{ctx}-{base_name}")
                i = 2
                while name in used:
                    name = slug(f"{src['id']}-{base_name}", 60) + f"-{i}"
                    i += 1
            used.add(name)
            if name in removed:
                continue
            out = SKILLS / name
            if skill_dir:
                shutil.copytree(skill_dir, out, symlinks=False, ignore_dangling_symlinks=True,
                                ignore=shutil.ignore_patterns(".git", ".DS_Store", ".claude-plugin"))
            else:
                out.mkdir(parents=True)
            new_text, desc = rewrite_skill_md(text, name)
            (out / "SKILL.md").write_text(new_text, encoding="utf-8")
            clean_nested(out)
            rel_src = str((skill_dir or skill_md).relative_to(repo_dir))
            catalog.append({
                "name": name,
                "source": src["repo"],
                "source_path": rel_src,
                "category": categorize(name, desc),
                "description": desc[:300],
                "path": f"skills/{name}/SKILL.md",
            })
            count += 1
        print(f"{src['id']:<10} {count:>5} skills")

    print(f"{'team':<10} {add_team(catalog):>5} skills")
    write_catalogs(catalog)


def add_team(catalog):
    """Copy team-skills/<name>/ into the plugin and add catalog entries. Returns the count."""
    valid = set(CATEGORY_NAMES)
    count = 0
    for d in sorted(TEAM.iterdir()) if TEAM.exists() else []:
        skill_md = d / "SKILL.md"
        if not skill_md.is_file():
            continue
        name = slug(d.name)
        out = SKILLS / name
        if name in ROUTERS or out.exists():
            print(f"!! team skill {d.name} skipped: the name is already taken", file=sys.stderr)
            continue
        shutil.copytree(d, out, symlinks=False, ignore_dangling_symlinks=True,
                        ignore=shutil.ignore_patterns(".git", ".DS_Store", ".claude-plugin"))
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        fm_raw, body = split_frontmatter(text)
        meta = parse_meta(fm_raw)
        category = meta.pop("category", None)  # catalog only, not a skill frontmatter field
        if fm_raw is not None:
            text = "---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True, width=100000) + "---\n" + body
        new_text, desc = rewrite_skill_md(text, name)
        (out / "SKILL.md").write_text(new_text, encoding="utf-8")
        catalog.append({
            "name": name,
            "source": "team",
            "source_path": f"team-skills/{d.name}",
            "category": category if category in valid else categorize(name, desc),
            "description": desc[:300],
            "path": f"skills/{name}/SKILL.md",
        })
        count += 1
    return count


def write_catalogs(catalog):
    bad = sorted({e["category"] for e in catalog} - set(CATEGORY_NAMES))
    if bad:
        raise SystemExit(f"!! categories not in categories.json: {bad}")
    catalog.sort(key=lambda e: (CATEGORY_NAMES.index(e["category"]), e["name"]))
    (PLUGIN / "catalog.json").write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    # one line per skill, so the router skills can grep it instead of loading 3 MB of JSON
    tsv = ["name\tcategory\tsource\tdescription"]
    tsv += ["\t".join([e["name"], e["category"], e["source"], " ".join(e["description"].split())]) for e in catalog]
    (PLUGIN / "catalog.tsv").write_text("\n".join(tsv) + "\n", encoding="utf-8")
    write_catalog_md(catalog)
    (SKILLS / "list-skills" / "OVERVIEW.md").write_text(overview_md([e["category"] for e in catalog], "/we-brand:"), encoding="utf-8")
    print(f"total      {len(catalog):>5} skills")


def overview_md(categories, prefix):
    """The fixed category table /list-skills prints verbatim. Built at build time, never by Claude."""
    counts = {c: categories.count(c) for c in CATEGORY_NAMES}
    lines = [f"we-brand is a library of {len(categories):,} skills in {len(CATEGORY_NAMES)} categories.", "",
             "| Category | Name | Skills | Typical uses |", "|---|---|---|---|"]
    lines += [f"| {c['label']} | `{c['name']}` | {counts[c['name']]:,} | {c['uses']} |" for c in CATEGORY_INFO]
    lines += ["", f"- `{prefix}list-skills <name>` lists one category.", f"- `{prefix}list-skills <keyword>` searches all skills.",
              f"- `{prefix}help-me <task>` picks a skill for a task.", f"- `{prefix}im-lost` asks a few questions first.",
              f"- `{prefix}add-skill` adds a skill for the whole team."]
    return "\n".join(lines) + "\n"


def recategorize():
    """Re-apply categories.json to the current catalog, without fetching sources."""
    catalog = json.loads((PLUGIN / "catalog.json").read_text(encoding="utf-8"))
    for e in catalog:
        e["category"] = categorize(e["name"], e["description"])
    write_catalogs(catalog)


def write_catalog_md(catalog):
    by_cat = {c: [] for c in CATEGORY_NAMES}
    for e in catalog:
        by_cat.setdefault(e["category"], []).append(e)
    lines = ["# Skill catalog", "", f"{len(catalog)} skills. Run any with `/we-brand:<name>`, or ask `/we-brand:help-me`.", ""]
    lines += [f"- [{c}](#{c}) ({len(v)})" for c, v in by_cat.items()]
    for cat, entries in by_cat.items():
        lines += ["", f"## {cat}", "", "| Skill | Source | What it does |", "|---|---|---|"]
        for e in entries:
            d = e["description"].replace("|", "\\|")
            lines.append(f"| `{e['name']}` | {e['source']} | {d} |")
    (ROOT / "CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, help="directory holding source clones")
    ap.add_argument("--no-fetch", action="store_true", help="use existing clones, no git calls")
    ap.add_argument("--recategorize", action="store_true", help="only re-apply categories.json to the current catalog")
    a = ap.parse_args()
    if a.recategorize:
        recategorize()
        sys.exit()
    if not a.cache:
        ap.error("--cache is required")
    a.cache.mkdir(parents=True, exist_ok=True)
    vendor(a.cache.resolve(), not a.no_fetch)
