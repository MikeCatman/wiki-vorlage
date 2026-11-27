#!/usr/bin/env python3
"""Baut index.md und overview.md aus dem Vault-Zustand neu.

Bestehende Ein-Zeilen-Beschreibungen in index.md bleiben erhalten (Match ueber den
Dateinamen). Fehlende Seiten bekommen eine Zeile aus Frontmatter oder erstem Absatz.
"""
import collections
import datetime
import os
import re
import shutil

def _wiki_dir():
    env = os.environ.get("WIKI_DIR")
    if env:
        return env
    local = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(os.path.join(local, "SCHEMA.md")):
        return local
    return "/root/wiki"


WIKI = _wiki_dir()
TODAY = datetime.date.today().isoformat()
LINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
FOLDERS = ("concepts", "entities", "comparisons", "queries", "references", "reviews")
SKIP_DIRS = {"raw", "Templates", "_archive", "digests", "scripts", ".git", ".obsidian"}
TYPE_SECTIONS = {"comparisons": "Comparisons", "references": "References",
                 "queries": "Queries", "reviews": "Reviews"}


def active_folders():
    """Alle Ordner mit .md-Dateien, unabhängig vom Namen des Vaults."""
    out = []
    for d in sorted(os.listdir(WIKI)):
        p = os.path.join(WIKI, d)
        if not os.path.isdir(p) or d in SKIP_DIRS or d.startswith((".", "_")):
            continue
        if any(f.endswith(".md") for f in os.listdir(p)):
            out.append(d)
    return out or list(FOLDERS)


def pages_in(folder):
    d = os.path.join(WIKI, folder)
    if not os.path.isdir(d):
        return []
    return sorted(f for f in os.listdir(d) if f.endswith(".md"))


def fm_and_body(path):
    txt = open(path, encoding="utf-8").read()
    fm = {}
    body = txt
    if txt.startswith("---"):
        end = txt.find("\n---", 3)
        if end != -1:
            for line in txt[3:end].splitlines():
                if ":" in line and not line.startswith((" ", "\t", "-")):
                    k, v = line.split(":", 1)
                    fm[k.strip()] = v.strip()
            body = txt[end + 4:]
    return fm, body


def one_liner(fm, body, limit=170):
    for key in ("verdict", "description", "summary", "title"):
        v = (fm.get(key) or "").strip().strip('"')
        if v:
            return v[:limit]
    for line in body.splitlines():
        s = line.strip()
        if s and not s.startswith(("#", ">", "|", "-", "!", "[", "---")):
            s = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).split("|")[0].split("/")[-1], s)
            s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
            s = re.sub(r"[*_`]", "", s)
            return s[:limit]
    return os.path.basename(body)[:limit]


def existing_lines():
    """Alte Index-Zeilen, nach Zielpfad UND nach Dateiname, damit eine Seite ihre
    eigene Zeile bekommt und nicht die ihrer Review-Kopie."""
    path = os.path.join(WIKI, "index.md")
    by_path, by_stem = {}, {}
    if not os.path.exists(path):
        return by_path, by_stem
    for line in open(path, encoding="utf-8").read().splitlines():
        m = LINK_RE.search(line)
        if not m or not line.startswith("- "):
            continue
        tgt = m.group(1).split("|")[0].split("#")[0].strip()
        rel = tgt[:-3] if tgt.endswith(".md") else tgt
        stem = os.path.basename(rel)
        by_path.setdefault(rel.lower(), line.strip())
        by_stem.setdefault(stem.lower(), []).append((rel.lower(), line.strip()))
    return by_path, by_stem


def main():
    old_by_path, old_by_stem = existing_lines()
    used = set()
    sections = collections.defaultdict(list)
    total_listed = 0
    new_lines = 0

    folders = active_folders()
    for folder in folders:
        for f in pages_in(folder):
            rel = "%s/%s" % (folder, f)
            fm, body = fm_and_body(os.path.join(WIKI, rel))
            stem = f[:-3]
            line = old_by_path.get(rel.lower())
            if line and rel.lower() in used:
                line = None
            if line:
                used.add(rel.lower())
            else:
                cands = old_by_stem.get(stem.lower()) or []
                for cand_rel, cand_line in cands:
                    if cand_rel in used:
                        continue
                    # eine Review-Zeile darf nicht die Sachseite adoptieren
                    if cand_rel.startswith("reviews/") and folder != "reviews":
                        continue
                    line = cand_line
                    used.add(cand_rel)
                    break
            ambiguous = sum(1 for folder2 in folders for f2 in pages_in(folder2) if f2 == f) > 1
            link_target = rel[:-3] if ambiguous else stem
            if not line:
                line = "- [[%s]] — %s" % (link_target, one_liner(fm, body))
                new_lines += 1
            total_listed += 1
            if folder in TYPE_SECTIONS:
                sections[TYPE_SECTIONS[folder]].append((stem, line))
            else:
                domain = (fm.get("domain") or folder).strip()
                sections["Domain: " + domain].append((stem, line))

    def emit(title, items, comment=None):
        if not items:
            return []
        out = ["## " + title]
        if comment:
            out.append("<!-- %s -->" % comment)
        out.extend(line for _, line in sorted(items))
        out.append("")
        return out

    L = ["# Wiki Index", "",
         "> Inhaltskatalog. Jede Seite ist unter ihrem Typ mit einer Ein-Zeilen-Zusammenfassung gelistet.",
         "| Last updated: %s | Total pages: %d |" % (TODAY, total_listed), ""]
    meta_files = [("ANLEITUNG.md", "Schritt fuer Schritt von Null"),
                  ("purpose.md", "Warum dieses Wiki existiert"),
                  ("README.md", "Einstieg und Arbeitsweise"),
                  ("ERSTER-PROMPT.md", "Der erste Satz an die KI"),
                  ("SCHEMA.md", "Regeln, Felder, Ordner"),
                  ("overview.md", "Vault-Status mit Zahlen"),
                  ("roadmap.md", "Phasen und Bedingungen"),
                  ("log.md", "Protokoll aller Aenderungen")]
    meta_bullets = ["- [[%s]] — %s" % (f, why) for f, why in meta_files
                    if os.path.exists(os.path.join(WIKI, f))]
    digests = pages_in("digests")
    if digests:
        meta_bullets.append("- [[digests/%s|Digests]] — %d automatische Zusammenfassungen" % (digests[-1][:-3], len(digests)))
    if meta_bullets:
        L += ["## Meta"] + meta_bullets + [""]
    for name in sorted(k for k in sections if k.startswith("Domain: ")):
        L += emit(name, sections[name])
    for name in ("Comparisons", "References", "Queries", "Reviews"):
        L += emit(name, sections.get(name, []))

    out_path = os.path.join(WIKI, "index.md")
    arch = os.path.join(WIKI, "_archive")
    os.makedirs(arch, exist_ok=True)
    arch_path = os.path.join(arch, "index-%s.md" % TODAY)
    if os.path.exists(out_path) and not os.path.exists(arch_path):
        shutil.copy2(out_path, arch_path)
    open(out_path, "w", encoding="utf-8").write("\n".join(L).rstrip("\n") + "\n")

    # overview.md neu
    counts = {f: len(pages_in(f)) for f in folders}
    raw = sum(len([x for x in files if x.endswith(".md")])
              for _, _, files in os.walk(os.path.join(WIKI, "raw")))
    templates = sum(len([x for x in files if x.endswith(".md")])
                    for _, _, files in os.walk(os.path.join(WIKI, "Templates")))
    meta = len([f for f in os.listdir(WIKI) if f.endswith(".md")])
    total = 0
    for root_dir, dirs, files in os.walk(WIKI):
        dirs[:] = [d for d in dirs if d not in (".git", "_archive")]
        total += sum(1 for f in files if f.endswith(".md"))
    listed = sum(counts.values()) + raw + templates + meta + len(pages_in("digests"))
    ov = ["---", "title: Wiki Overview", "created: 2026-10-27", "updated: %s" % TODAY,
          "type: summary", "domain: meta", "tags: [meta, overview]", "sources: []",
          "confidence: high", "---", "", "# Wiki Overview", "",
          "> Globaler Status des Wissens-Vaults. Wird bei jedem Pflege-Lauf automatisch aktualisiert.", "",
          "## Kennzahlen (Stand: %s)" % TODAY, "", "| Metrik | Wert |", "|--------|------|"]
    for k in folders:
        ov.append("| %s | %d |" % (k.capitalize(), counts[k]))
    ov += ["| Raw Sources | %d |" % raw, "| Templates | %d |" % templates,
           "| Digests | %d |" % len(pages_in("digests")), "| Meta-Dateien | %d |" % meta]
    if total - listed > 0:
        ov.append("| Sonstige (verschachtelt) | %d |" % (total - listed))
    ov += ["| Gesamt (alle .md) | %d |" % total, "",
           "Fuer Details siehe [[index.md]].", "", "## Letzte Aktivitaeten", "",
           "Siehe [[log.md]] fuer das vollstaendige Aktionsprotokoll.", ""]
    open(os.path.join(WIKI, "overview.md"), "w", encoding="utf-8").write("\n".join(ov))

    print("index.md: %d Seiten gelistet, %d Zeilen neu erzeugt, %d aus altem Index uebernommen"
          % (total_listed, new_lines, total_listed - new_lines))
    print("overview.md: gesamt %d .md-Dateien" % total)


if __name__ == "__main__":
    main()
