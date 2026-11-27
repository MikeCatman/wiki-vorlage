# Dein Wiki

Dieses Wiki ist das Gedächtnis deines Unternehmens. Es sammelt, wie deine Abläufe funktionieren, damit du sie wiederfindest und damit deine KI daraus antworten kann, ohne zu raten.

**Wenn du bei Null anfängst: lies `ANLEITUNG.md`.** Dort steht jeder Schritt mit Erklärung, von der Installation bis zum ersten Prozess.

Kurzfassung, wenn alles schon läuft: du erzählst, deine KI schreibt, du liest gegen, und wenn die Seite stimmt, wird `nachweis` von `offen` auf das heutige Datum gesetzt.

## Was du tust

Du erzählst. Deine KI schreibt auf. Du liest gegen.

Es gibt genau einen Ablauf, den du dir merken musst:

1. Du beschreibst einen Ablauf, den du regelmäßig machst.
2. Deine KI legt daraus eine Seite in `prozesse/` an und trägt sie in `prozesse/inventar.md` ein.
3. Du liest die Seite und sagst, was falsch ist oder fehlt.
4. Wenn die Seite stimmt, wird `nachweis:` von `offen` auf das heutige Datum gesetzt.

Punkt 3 ist der Kern. Eine Seite ohne dein Gegenlesen ist nur eine Vermutung der KI.

## Wie du anfängst

Sag deiner KI: *"Lies SKILL-prozess-inventar und nimm mit mir einen Prozess auf."*

Dann nimm den Ablauf, der dich am häufigsten ärgert. Nicht den wichtigsten, den häufigsten. Der ist in zehn Minuten beschrieben und bringt am meisten.

## Was du erwarten kannst

- Nach zwei Wochen: deine zehn wichtigsten Abläufe stehen geschrieben da, mit Lücken markiert.
- Nach vier Wochen: du kannst deiner KI Fragen stellen, und sie antwortet aus deinen Seiten, mit Fundstelle.
- Was du nicht erwarten solltest: dass die KI deine Abläufe von selbst versteht oder dass sie Entscheidungen für dich trifft.

## Ordner

`prozesse/` sind deine Abläufe, `wissen/` ist alles Fachliche, `raw/` sind Quellen im Original, `Templates/` sind Vorlagen, `_archive/` ist der Friedhof für Ersetztes.

Die Regeln stehen in `SCHEMA.md`. Du musst sie nicht auswendig können, deine KI liest sie.

`_beispiel/` enthält zwei ausgefüllte Beispielseiten. Nur zum Anschauen, sie gehören nicht zu deinen Prozessen.

## Was wohin gehört

- `SKILL-prozess-inventar.md` ist keine Wiki-Seite. Sie wird nach `~/.hermes/skills/prozesse/prozess-inventar/SKILL.md` kopiert, damit Hermes sie bei jedem Gespräch lädt. Der Dateiname `SKILL.md` ist Pflicht.
- Alles andere in diesem Ordner ist das Wiki selbst.
- `ANLEITUNG.md` ist die Reihenfolge für den Anfang, `ERSTER-PROMPT.md` der erste Satz an die KI.
