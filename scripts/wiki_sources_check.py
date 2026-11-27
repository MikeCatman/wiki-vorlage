#!/usr/bin/env python3
"""Prueft die Verweise zwischen Wiki-Seiten und Rohquellen.

Drei Fragen:
  1. Zeigt eine Seite auf eine Rohquelle, die es nicht gibt? (toter Verweis)
  2. Welche Rohquelle referenziert keine Seite? (Ingest ohne Ergebnis)
  3. Welche Rohquelle kennt nur ihre Review? (Quelle haengt an einem Blatt)
"""
import collections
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
PAGE_FOLDERS = ("concepts", "entities", "comparisons", "queries", "references")
RAW = os.path.join(WIKI, "raw")


def split_fm(txt):
    if not txt.startswith("---"):
        return None
    end = txt.find("\n---", 3)
    return txt[3:end] if end != -1 else None


def parse_list(fm, key):
    """Liest eine YAML-Liste, einzeilig [a, b] oder mehrzeilig mit '- a'."""
    if fm is None:
        return []
    m = re.search(r"^%s:[ \t]*(.*)$" % key, fm, re.M)
    if not m:
        return []
    val = m.group(1).strip()
    items = []
    if val.startswith("["):
        inner = val.strip("[]")
        items = [x.strip() for x in inner.split(",") if x.strip()]
    elif val:
        items = [val]
    else:
        # mehrzeilig: bis zur naechsten Key-Zeile
        rest = fm[m.end():].splitlines()
        for line in rest:
            if re.match(r"^\S", line) and not line.startswith("-"):
                break
            s = line.strip()
            if s.startswith("-"):
                items.append(s[1:].strip())
    out = []
    for i in items:
        i = i.strip().strip('"').strip("'")
        if i and i not in ("[]", "none"):
            out.append(i)
    return out


def main():
    pages = {}
    for folder in PAGE_FOLDERS:
        d = os.path.join(WIKI, folder)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not f.endswith(".md"):
                continue
            rel = folder + "/" + f
            fm = split_fm(open(os.path.join(d, f), encoding="utf-8").read())
            pages[rel] = parse_list(fm, "sources")

    raw_files = set()
    for root, _, files in os.walk(RAW):
        for f in sorted(files):
            if f.endswith(".md"):
                raw_files.add(os.path.relpath(os.path.join(root, f), WIKI).replace(os.sep, "/"))

    review_src = collections.defaultdict(list)
    rev_dir = os.path.join(WIKI, "reviews")
    for f in sorted(os.listdir(rev_dir)):
        if not f.endswith(".md"):
            continue
        fm = split_fm(open(os.path.join(rev_dir, f), encoding="utf-8").read())
        for s in parse_list(fm, "source"):
            review_src[s].append("reviews/" + f)

    dangling, urls, referenced, per_page = [], [], set(), {}
    for rel, srcs in pages.items():
        if not srcs:
            per_page[rel] = 0
            continue
        per_page[rel] = len(srcs)
        for s in srcs:
            if s.startswith("http://") or s.startswith("https://"):
                urls.append((rel, s))
            elif s not in raw_files:
                dangling.append((rel, s))
            else:
                referenced.add(s)

    page_without_sources = [p for p, n in per_page.items() if n == 0]
    only_review = sorted(r for r in raw_files if r not in referenced and r in review_src)
    unused = sorted(r for r in raw_files if r not in referenced and r not in review_src)

    print("Seiten mit sources[]: %d von %d" % (sum(1 for n in per_page.values() if n), len(per_page)))
    print("Rohquellen: %d | von einer Seite referenziert: %d" % (len(raw_files), len(referenced)))
    print()
    print("1) Tote Verweise (%d)" % len(dangling))
    for rel, s in dangling:
        print("   %-40s -> %s" % (rel, s))
    print()
    print("2) URLs als Quelle, keine Rohdatei (%d)" % len(urls))
    for rel, s in urls:
        print("   %-40s -> %s" % (rel, s[:80]))
    print()
    print("3) Rohquelle haengt nur an ihrer Review (%d)" % len(only_review))
    for r in only_review:
        print("   %-55s %s" % (r, ", ".join(review_src[r])))
    print()
    print("4) Rohquelle ohne jeden Verweis (%d)" % len(unused))
    for r in unused:
        print("   " + r)
    print()
    print("5) Seiten ohne sources[] (%d)" % len(page_without_sources))
    for p in page_without_sources:
        print("   " + p)


if __name__ == "__main__":
    main()
