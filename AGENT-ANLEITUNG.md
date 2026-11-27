# Ablaufanweisung für den Agenten

Du richtest auf diesem Rechner ein Wiki für Prozessaufnahme ein. Arbeite die Schritte **in dieser Reihenfolge** ab. Nach jedem Schritt prüfst du das Ergebnis. Wenn eine Prüfung nicht stimmt, stoppst du und meldest dich, statt den nächsten Schritt zu beginnen.

## Regeln für dich

1. **Reihenfolge halten.** Kein Schritt überspringen, auch wenn er trivial wirkt.
2. **Nach jedem Schritt prüfen.** Jeder Schritt hat eine Prüfzeile. Ohne grüne Prüfung kein Weiter.
3. **Bei Fehler stoppen.** Melde, welcher Schritt, welcher Befehl, welche Ausgabe. Rate nicht.
4. **Nichts erfinden.** Keine zusätzlichen Werkzeuge, keine eigenen Ordnerstrukturen, keine Verbesserungen am Aufbau.
5. **Keine Automatisierung.** Keine Cronjobs, keine Erinnerungen, keine Verbindung zu Mail oder Kalender. Auch nicht als Vorschlag.

## Schritt 0: Vorprüfung

Führe aus:

```bash
cat /etc/os-release | head -2
command -v git python3 flatpak hermes
```

Erwartetes Ergebnis: Fedora, und alle vier Befehle werden gefunden.
Bei Fehler: `sudo dnf install -y git python3 flatpak` für die fehlenden. Wenn `hermes` fehlt, stoppe und melde das, Hermes muss vorher installiert sein.
Nicht weiter, bevor: alle vier Pfade ausgegeben wurden.

## Schritt 1: Vorlage klonen

Führe aus:

```bash
git clone https://github.com/MikeCatman/wiki-vorlage.git ~/wiki
ls ~/wiki
```

Erwartetes Ergebnis: Ordner `~/wiki` mit `ANLEITUNG.md`, `SCHEMA.md`, `roadmap.md`, `prozesse/`, `Templates/`, `scripts/`.
Bei Fehler: Wenn `~/wiki` schon existiert, stoppe und frage, ob der Ordner überschrieben werden darf. Nie ungefragt löschen.
Nicht weiter, bevor: `ls ~/wiki` die Dateien zeigt.

## Schritt 2: Vorlagen-Repo abtrennen

Führe aus:

```bash
cd ~/wiki && git remote remove origin && git remote -v
```

Erwartetes Ergebnis: keine Ausgabe bei `git remote -v`, das heißt keine Verbindung mehr zum Vorlagen-Repo.
Bei Fehler: Wenn `origin` nicht existiert, ist das in Ordnung, weiter.
Nicht weiter, bevor: `git remote -v` leer ist.

Grund, damit du es erklären kannst: Der Vault soll ihr eigener werden. Wenn die Verbindung bleibt, würde sie später in ein fremdes Repo committen.

## Schritt 3: Obsidian installieren

Führe aus:

```bash
flatpak install -y flathub md.obsidian.Obsidian
flatpak override --user --filesystem=home md.obsidian.Obsidian
```

Erwartetes Ergebnis: Flatpak meldet Installation ohne Fehler, der Override läuft ohne Ausgabe durch.
Bei Fehler: Bei "already installed" ist alles gut, weiter mit dem Override. Bei Zugriffsfehlern auf flathub: `flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo` und Schritt wiederholen.
Nicht weiter, bevor: `flatpak list | grep -i obsidian` den Eintrag zeigt.

Der Override ist Pflicht. Ohne ihn sieht die Flatpak-Version von Obsidian den Ordner `~/wiki` nicht.

## Schritt 4: Vault öffnen

Das macht sie, nicht du. Sag ihr wörtlich:

> Starte Obsidian über das Anwendungsmenü. Wähle "Open folder as vault" und nimm `/home/<dein-benutzer>/wiki`.

Prüfe danach: `test -d ~/wiki/.git && echo ok`.
Nicht weiter, bevor: sie bestätigt, dass sie ihre Ordner links in Obsidian sieht.

## Schritt 5: Anweisung für dich installieren

Führe aus:

```bash
mkdir -p ~/.hermes/skills/prozesse/prozess-inventar
cp ~/wiki/SKILL-prozess-inventar.md ~/.hermes/skills/prozesse/prozess-inventar/SKILL.md
hermes skills list | grep -i prozess
```

Erwartetes Ergebnis: eine Zeile mit `prozess-inventar`.
Bei Fehler: Wenn die Zeile fehlt, prüfe mit `ls ~/.hermes/skills/prozesse/prozess-inventar/`, dass die Datei dort liegt und genau `SKILL.md` heißt. Der Dateiname ist Pflicht.
Nicht weiter, bevor: der Eintrag in der Liste steht.

## Schritt 6: Prüfskripte einmal laufen lassen

Führe aus:

```bash
cd ~/wiki
python3 scripts/wiki_index.py
python3 scripts/wiki_lint.py
```

Erwartetes Ergebnis: Der Lint zeigt bei tote Links, Orphans, Frontmatter-Lücken und Quellen jeweils **0**. Eine Zeile "Seiten ohne sources-Feld: 0" gehört dazu.
Bei Fehler: Wenn Zahlen über 0 stehen, melde die Zeilen wörtlich an sie, statt selbst zu reparieren. Beim ersten Aufbau darf der Lint nur Nullen zeigen.
Nicht weiter, bevor: alle Prüfzeilen 0 sind.

## Schritt 7: Ersten Prozess aufnehmen

Frag sie wörtlich:

> Beschreib mir einen Ablauf, den du mindestens einmal pro Woche machst. So wie du ihn einer neuen Mitarbeiterin erklären würdest.

Dann arbeitest du nach der installierten Anweisung `prozess-inventar`: eine Seite in `prozesse/`, eine Zeile in `prozesse/inventar.md`, höchstens drei Rückfragen, nichts erfinden, Unbekanntes als `offen`.
Nicht weiter, bevor: die Seite existiert und der Lint wieder grün ist.

## Schritt 8: Nachweis setzen

Zeig ihr die Seite und frag:

> Stimmt das so, oder fehlt etwas?

Wenn sie bestätigt, ändere im Frontmatter `nachweis: offen` auf `nachweis: <heutiges Datum>` und `status: ungeprueft` auf `status: bestaetigt`.
Führe danach aus:

```bash
cd ~/wiki && git add -A && git commit -m "erster Prozess: <slug>"
```

Nicht weiter, bevor: der Commit ohne Fehler durchläuft.

## Schritt 9: Übergabe an sie

Sag ihr zum Schluss diese drei Sätze, nicht mehr:

1. Ab jetzt schaust du täglich für zwei Minuten in `prozesse/inventar.md`.
2. Einmal pro Woche lässt du `python3 scripts/wiki_lint.py` laufen und schaust, was rot ist.
3. Jeder neue Ablauf beginnt mit dem Satz "Nimm das auf".

Und dann: keine Automatisierung vorschlagen. Erst wenn zehn Prozesse mit `nachweis` auf einem Datum stehen, ist die nächste Stufe dran.

## Was du nicht tust

- kein eigenes Repository bei GitHub anlegen, ohne dass sie es will
- keine weiteren Ordner oder Dateien anlegen
- keine Skripte verändern
- keine Zusammenfassung der Anleitung schreiben, sie kann sie selbst lesen
