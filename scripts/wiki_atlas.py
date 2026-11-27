#!/usr/bin/env python3
"""Rendert /root/wiki/atlas.canvas (JSON Canvas 1.0) aus den Wikilinks.

Eine Spalte pro Ordner, Knotenfarbe pro Typ, Kanten aus allen [[Wikilinks]].
"""
import json
import os
import re

def _wiki_dir():
    env = os.environ.get("WIKI_DIR")
    if env:
        return env
    local = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(os.path.join(local, "SCHEMA.md")):
        return local
    return "/root/wiki"


WIKI = _wiki_dir()
OUT = os.path.join(WIKI, "atlas.canvas")
LINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
SKIP = {"Templates", "_archive", ".git", ".obsidian"}
ORDER = ["root", "concepts", "entities", "comparisons", "references", "queries", "reviews", "digests", "raw"]
COLORS = {"root": "2", "concepts": "4", "entities": "5", "comparisons": "6",
          "references": "1", "queries": "3", "reviews": "2", "digests": "2", "raw": "1"}
W, H, GAP_Y, GAP_X = 280, 70, 26, 360


def pages():
    out = []
    for root, dirs, files in os.walk(WIKI):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        for f in sorted(files):
            if f.endswith(".md"):
                rel = os.path.relpath(os.path.join(root, f), WIKI).replace(os.sep, "/")
                out.append(rel)
    return out


def group_of(rel):
    return rel.split("/")[0] if "/" in rel else "root"


def main():
    allp = pages()
    stems, paths = {}, {}
    for p in allp:
        paths[p] = p
        paths[p[:-3]] = p
        if not p.startswith(("raw/", "Templates/")):
            stems.setdefault(os.path.basename(p)[:-3].lower(), p)

    def resolve(t, src):
        t = t.split("|")[0].split("#")[0].strip()
        if not t:
            return None
        if t.endswith(".md"):
            if t in paths:
                return paths[t]
            cand = os.path.normpath(os.path.join(os.path.dirname(src), t)).replace(os.sep, "/")
            return cand if cand in paths else None
        if "/" in t:
            return paths.get(t + ".md")
        return stems.get(t.lower())

    by_group = {}
    for p in allp:
        by_group.setdefault(group_of(p), []).append(p)

    nodes, edges = [], []
    columns = [g for g in ORDER if g in by_group]
    for col, g in enumerate(columns):
        x = col * GAP_X
        items = sorted(by_group[g])
        nodes.append({
            "id": "grp-" + g, "type": "group", "label": "%s (%d)" % (g, len(items)),
            "x": x - 20, "y": -60, "width": W + 40, "height": len(items) * (H + GAP_Y) + 60,
        })
        for i, p in enumerate(items):
            nodes.append({
                "id": p, "type": "file", "file": p,
                "x": x, "y": i * (H + GAP_Y), "width": W, "height": H,
                "color": COLORS.get(g, "2"),
            })

    seen = set()
    ids = {n["id"] for n in nodes if n["type"] == "file"}
    for p in allp:
        if p.startswith(("raw/", "Templates/")) and p not in ids:
            continue
        try:
            txt = open(os.path.join(WIKI, p), encoding="utf-8").read()
        except Exception:
            continue
        for m in LINK_RE.finditer(txt):
            tgt = resolve(m.group(1), p)
            if not tgt or tgt == p or tgt not in ids:
                continue
            key = (p, tgt)
            if key in seen:
                continue
            seen.add(key)
            edges.append({"id": "e%d" % len(edges), "fromNode": p, "toNode": tgt})

    canvas = {"nodes": nodes, "edges": edges}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(canvas, f, ensure_ascii=False, indent=1)
    files = sum(1 for n in nodes if n["type"] == "file")
    print("atlas.canvas: %d Knoten (%d Gruppen), %d Kanten, %.1f KB"
          % (files, len(columns), len(edges), os.path.getsize(OUT) / 1024))


if __name__ == "__main__":
    main()
