#!/usr/bin/env python3
"""Wiki-Lint fuer /root/wiki: tote Wikilinks, Orphans, fehlende Index-Eintraege, Frontmatter.

Nur lesend. Ausgabe: Markdown-Report auf stdout, optional --json.
"""
import argparse
import collections
import hashlib
import json
import os
import re
import sys

def _wiki_dir():
    env = os.environ.get("WIKI_DIR")
    if env:
        return env
    local = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(os.path.join(local, "SCHEMA.md")):
        return local
    return "/root/wiki"


WIKI = _wiki_dir()
SKIP_DIRS = {".git", ".obsidian", ".obsidian-*", "_archive"}
META = {"README.md", "SCHEMA.md", "index.md", "log.md", "overview.md", "purpose.md", "atlas.canvas"}
LINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
TYPE_DIRS = ("concepts", "entities", "comparisons", "queries", "references", "reviews")


def walk_pages():
    pages = []
    for root, dirs, files in os.walk(WIKI):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith((".", "_"))]
        for f in files:
            if f.endswith(".md"):
                rel = os.path.relpath(os.path.join(root, f), WIKI).replace(os.sep, "/")
                pages.append(rel)
    return sorted(pages)


def frontmatter(path):
    try:
        txt = open(os.path.join(WIKI, path), encoding="utf-8").read()
    except Exception:
        return {}, ""
    if not txt.startswith("---"):
        return {}, txt
    end = txt.find("\n---", 3)
    if end == -1:
        return {}, txt
    block = txt[3:end]
    body = txt[end + 4:]
    fm = {}
    for line in block.splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, body


def build_maps(pages, skip_top=()):
    stems = collections.defaultdict(list)
    paths = {}
    for p in pages:
        paths[p] = p
        paths[p[:-3]] = p
        if not (skip_top and p.split("/")[0] in skip_top):
            stems[os.path.basename(p)[:-3].lower()].append(p)
    return stems, paths


def resolve(target, src, stems, paths):
    t = target.split("|")[0].split("#")[0].strip()
    if not t:
        return None
    if t.endswith(".md"):
        if t in paths:
            return paths[t]
        rel = os.path.normpath(os.path.join(os.path.dirname(src), t)).replace(os.sep, "/")
        if rel in paths:
            return paths[rel]
        if t in {os.path.basename(k) for k in paths}:
            for k, v in paths.items():
                if os.path.basename(k) == t:
                    return v
        return None
    key = t.lower()
    if "/" in key:
        cand = key + ".md"
        if cand in paths:
            return paths[cand]
    if key.endswith(".md"):
        key = key[:-3]
    hits = stems.get(key) or stems.get(os.path.basename(key))
    if not hits:
        return None
    hits = [h for h in hits if h != src]  # nie auf sich selbst verlinken
    if not hits:
        return None
    if len(hits) == 1:
        return hits[0]
    same_dir = [h for h in hits if os.path.dirname(h) == os.path.dirname(src)]
    return same_dir[0] if same_dir else hits[0]


def check_sources():
    """Verweise zwischen Seiten und Rohquellen: tote Pfade und Rohquellen ohne Seite."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import wiki_sources_check as S  # lokal mitgeliefert, kein Paket

    raw_files = set()
    for root, _, files in os.walk(os.path.join(WIKI, "raw")):
        for f in files:
            if f.endswith(".md"):
                raw_files.add(os.path.relpath(os.path.join(root, f), WIKI).replace(os.sep, "/"))

    dangling, referenced, missing = [], set(), []
    for folder in ("concepts", "entities", "comparisons", "queries", "references"):
        d = os.path.join(WIKI, folder)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith(".md"):
                continue
            rel = folder + "/" + f
            fm = S.split_fm(open(os.path.join(d, f), encoding="utf-8").read())
            if fm is None or not re.search(r"^sources:", fm, re.M):
                missing.append(rel)
                continue
            for s in S.parse_list(fm, "sources"):
                if s.startswith("http") or s.startswith("https"):
                    continue
                if s in raw_files:
                    referenced.add(s)
                else:
                    dangling.append((rel, s))

    # Reviews zaehlen als Verweisquelle (Feld `source`)
    rev = os.path.join(WIKI, "reviews")
    if os.path.isdir(rev):
        for f in sorted(os.listdir(rev)):
            if not f.endswith(".md"):
                continue
            fm = S.split_fm(open(os.path.join(rev, f), encoding="utf-8").read())
            for s in S.parse_list(fm, "source"):
                if s in raw_files:
                    referenced.add(s)

    unused = sorted(r for r in raw_files if r not in referenced)
    return {"dangling": dangling, "unused": unused, "missing_field": missing}


def check_raw_sha():
    """Rohquellen: sha256 im Frontmatter muss den Body bestaetigen."""
    problems = []
    base = os.path.join(WIKI, "raw")
    for root, _, files in os.walk(base):
        for f in sorted(files):
            if not f.endswith(".md"):
                continue
            p = os.path.join(root, f)
            rel = os.path.relpath(p, WIKI).replace(os.sep, "/")
            txt = open(p, encoding="utf-8").read()
            if not txt.startswith("---"):
                problems.append((rel, "kein Frontmatter", ""))
                continue
            end = txt.find("\n---", 3)
            if end == -1:
                problems.append((rel, "Frontmatter nicht geschlossen", ""))
                continue
            fm, body = txt[3:end], txt[end + 4:]
            m = re.search(r"^sha256:\s*(\S+)\s*$", fm, re.M)
            if not m:
                problems.append((rel, "sha256 fehlt", ""))
                continue
            actual = hashlib.sha256(body.strip().encode("utf-8")).hexdigest()
            if m.group(1) != actual:
                problems.append((rel, "weicht ab", m.group(1)[:12] + " != " + actual[:12]))
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    pages = walk_pages()
    type_dirs = tuple(sorted({p.split("/")[0] for p in pages if "/" in p} - {"raw", "Templates", "digests"}))
    stems, paths = build_maps(pages, skip_top=("Templates", "raw"))
    # Review-Kopien ans Ende, damit ein nackter Link zuerst die Sachseite trifft
    for k in stems:
        stems[k].sort(key=lambda p: p.startswith("reviews/"))

    outbound = collections.defaultdict(set)
    dead = collections.defaultdict(list)
    inbound = collections.Counter()

    for p in pages:
        txt = open(os.path.join(WIKI, p), encoding="utf-8").read()
        if p.startswith(("raw/", "Templates/")):
            continue  # Rohquellen bleiben unveraendert, Syntax-Beispiele sind keine toten Links
        for m in LINK_RE.finditer(txt):
            tgt = resolve(m.group(1), p, stems, paths)
            if tgt is None:
                dead[p].append(m.group(1))
            elif tgt != p:
                outbound[p].add(tgt)
                inbound[tgt] += 1

    index_txt = open(os.path.join(WIKI, "index.md"), encoding="utf-8").read() if os.path.exists(
        os.path.join(WIKI, "index.md")) else ""
    indexed = set()
    for m in LINK_RE.finditer(index_txt):
        tgt = resolve(m.group(1), "index.md", stems, paths)
        if tgt:
            indexed.add(tgt)

    content_pages = [p for p in pages
                     if p.split("/")[0] in type_dirs and p.split("/")[0] != "reviews"
                     and os.path.basename(p) not in ("inventar.md", "index.md")]
    orphans = [p for p in content_pages if inbound[p] == 0]
    few = [p for p in content_pages if len(outbound[p]) < 2]
    not_indexed = [p for p in content_pages if p not in indexed]

    fm_problems = []
    for p in content_pages + [x for x in pages if x.split("/")[0] == "reviews"]:
        fm, _ = frontmatter(p)
        missing = [k for k in ("title" if not p.startswith("reviews/") else "source", "domain") if not fm.get(k)]
        if not p.startswith("reviews/") and not fm.get("type"):
            missing.append("type")
        if missing:
            fm_problems.append((p, missing))

    dupes = {k: v for k, v in stems.items() if len(v) > 1 and k not in META_STEMS}
    report = {
        "pages": len(pages),
        "raw_sha": check_raw_sha(),
        "sources": check_sources(),
        "counts": collections.Counter(p.split("/")[0] if "/" in p else "root" for p in pages),
        "dead": {k: sorted(set(v)) for k, v in dead.items()},
        "orphans": sorted(orphans),
        "few_links": sorted(few),
        "not_indexed": sorted(not_indexed),
        "frontmatter": fm_problems,
        "duplicate_stems": dupes,
        "edges": sum(len(v) for v in outbound.values()),
    }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
        return 0

    print("# Wiki-Lint %s\n" % __import__("datetime").date.today().isoformat())
    print("Seiten: %d, Wikilink-Kanten: %d\n" % (report["pages"], report["edges"]))
    print("| Ordner | Seiten |")
    print("|---|---|")
    for k, v in sorted(report["counts"].items()):
        print("| %s | %d |" % (k, v))
    print("\n## Tote Links (%d)" % sum(len(v) for v in dead.values()))
    if not dead:
        print("_keine_")
    for f, targets in sorted(dead.items()):
        print("- `%s`: %s" % (f, ", ".join("`%s`" % t for t in sorted(set(targets)))))
    print("\n## Orphans (%d)" % len(orphans))
    for p in orphans:
        print("- `%s`" % p)
    print("\n## Weniger als 2 Outbound-Links (%d)" % len(few))
    for p in few:
        print("- `%s` (%d)" % (p, len(outbound[p])))
    print("\n## Nicht in index.md (%d)" % len(not_indexed))
    for p in not_indexed:
        print("- `%s`" % p)
    print("\n## Frontmatter-Luecken (%d)" % len(fm_problems))
    for p, missing in fm_problems:
        print("- `%s`: %s" % (p, ", ".join(missing)))
    print("\n## Rohquellen mit falschem sha256 (%d)" % len(report["raw_sha"]))
    for rel, reason, detail in report["raw_sha"]:
        print("- `%s`: %s %s" % (rel, reason, detail))
    src = report["sources"]
    print("\n## Quellen-Verweise")
    print("- tote Verweise auf Rohdateien: **%d**" % len(src["dangling"]))
    for rel, s in src["dangling"]:
        print("  - `%s` -> `%s`" % (rel, s))
    print("- Rohquellen ohne jeden Verweis: **%d**" % len(src["unused"]))
    for rel in src["unused"]:
        print("  - `%s`" % rel)
    print("- Seiten ohne sources-Feld: **%d**" % len(src["missing_field"]))
    for rel in src["missing_field"]:
        print("  - `%s`" % rel)
    if dupes:
        print("\n## Doppelte Dateinamen (%d)" % len(dupes))
        for k, v in dupes.items():
            print("- `%s`: %s" % (k, ", ".join(v)))
    return 0


META_STEMS = {os.path.basename(m)[:-3].lower() for m in META if m.endswith(".md")}

if __name__ == "__main__":
    sys.exit(main())
