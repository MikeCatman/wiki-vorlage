# Schema

Kurz gehalten. Wer mehr braucht, fragt.

## Zweck

Dieses Wiki ist das Gedächtnis des Unternehmens. Es hält fest, wie die Dinge laufen, damit dieses Wissen nicht nur im Kopf einer Person liegt und eine KI daraus antworten kann.

## Ordner

| Ordner | Inhalt |
|---|---|
| `prozesse/` | ein Eintrag pro wiederkehrendem Ablauf, dazu `inventar.md` als Übersicht |
| `wissen/` | Fachliches, Methoden, Entscheidungen, Begriffe |
| `raw/` | Quellen im Original, unverändert (Artikel, Vorlagen, Screenshots als Text) |
| `Templates/` | Vorlagen, eine pro Seitentyp |
| `_archive/` | alles, was ersetzt wurde, nie löschen |

## Frontmatter

Jede Seite beginnt mit diesem Block:

```yaml
---
title: Titel in ihrer Sprache
created: JJJJ-MM-TT
updated: JJJJ-MM-TT
type: prozess | wissen | quelle
domain: prozesse | wissen
tags: []
sources: []
confidence: high | medium | low
status: ungeprueft | bestaetigt
nachweis: offen | JJJJ-MM-TT
---
```

`nachweis` ist das wichtigste Feld. `offen` heißt: diese Seite ist noch nicht mit ihr durchgesprochen. Das ist kein Fehler, das ist der Normalfall am Anfang. Erst wenn die Seite stimmt, wird daraus ein Datum.

## Regeln

1. **Eine Seite pro Ding.** Nicht ein Sammelblatt für alles zum Thema X.
2. **Ihre Wörter.** Keine Übersetzung in Beratersprache, keine Umbenennung ihrer Begriffe.
3. **Nichts erfinden.** Lücke bleibt Lücke und wird als `offen` markiert.
4. **Mindestens zwei Links** pro Seite auf verwandte Seiten.
5. **Jede Änderung ins `log.md`**, eine Zeile reicht.
6. **Quellen nach `raw/`**, nie in die Seite hineinkopieren.

## Prüfen

```bash
python3 scripts/wiki_lint.py     # tote Links, fehlende Felder, verwaiste Seiten
python3 scripts/wiki_index.py    # index.md und overview.md neu bauen
```

Der Lint muss grün sein, bevor eine Seite als fertig gilt. Grün heißt: 0 tote Links, 0 Seiten ohne Quellenfeld, 0 Frontmatter-Lücken.

## Was in Phase 1 nicht hierher gehört

Cronjobs, Automatisierungen, Agenten mit Schreibrechten nach außen, Verbindungen zu Mail oder Kalender. Erst aufnehmen, dann prüfen, dann - viel später - übergeben.
