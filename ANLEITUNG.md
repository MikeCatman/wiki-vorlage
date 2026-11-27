# Dein Wiki aufbauen

Eine Anleitung von Null. Jeder Schritt sagt dir, was du tust, warum du es tust, und woran du merkst, dass es geklappt hat. Nichts davon musst du dir merken, du kannst immer hier nachlesen.

Die Reihenfolge ist wichtig. Jeder Schritt baut auf dem vorherigen auf.

---

## Was hier eigentlich entsteht

Drei Dinge, die zusammenspielen:

1. **Ein Wiki.** Ein Ordner mit Textdateien, in dem steht, wie dein Geschäft läuft. Die Dateien sind einfache `.md`-Dateien, du kannst sie mit jedem Texteditor öffnen.
2. **Obsidian.** Das Programm, mit dem du diesen Ordner schön siehst. Es ist nur ein Fenster auf deine Dateien, kein eigenes System. Wenn Obsidian morgen verschwindet, sind deine Dateien immer noch da.
3. **Hermes.** Die KI, die mitschreibt, wenn du erzählst. Sie liest das Wiki und legt neue Seiten darin an.

Dazu kommen kleine Prüfprogramme, die aufpassen, dass die Verlinkung nicht kaputtgeht. Sie heißen Skripte und laufen auf Knopfdruck.

Der Nutzen in einem Satz: **dein Wissen liegt nicht mehr nur in deinem Kopf, sondern an einem Ort, den du und die KI lesen können.**

---

## Schritt 1: Obsidian installieren

**Warum:** Ohne Obsidian geht es auch, aber es ist unangenehm. Du siehst dann nur Dateien im Dateimanager.

**Was du tust (Fedora):**

1. Flatpak installieren, falls noch nicht da: `sudo dnf install -y flatpak`
2. Obsidian holen: `flatpak install -y flathub md.obsidian.Obsidian`
3. **Wichtig, sonst sieht Obsidian dein Wiki nicht:** Flatpak kapselt Programme ab. Gib Obsidian Zugriff auf deinen Home-Ordner:
   `flatpak override --user --filesystem=home md.obsidian.Obsidian`
4. Starten: `flatpak run md.obsidian.Obsidian`

Wenn du kein Flatpak willst, geht auch die AppImage von `obsidian.md`: herunterladen, `chmod +x Obsidian-*.AppImage`, dann starten.

**Woran du merkst, dass es geklappt hat:** Obsidian startet und fragt, ob du einen neuen Vault anlegen oder einen bestehenden Ordner öffnen willst.

**Wenn es hakt:** AppImage startet nicht? Meist fehlt das Ausführbar-Recht (`chmod +x`, siehe oben). Flatpak-Obsidian sieht keine Dateien? Dann fehlt Punkt 3.

---

## Schritt 2: Den Wiki-Ordner anlegen und öffnen

**Warum:** Ein Vault ist bei Obsidian nichts Besonderes. Es ist ein normaler Ordner. Das ist die wichtigste Eigenschaft des ganzen Aufbaus: deine Daten gehören dir, in einem Ordner, den du kopieren und sichern kannst.

**Was du tust:**

1. Lege einen Ordner an, zum Beispiel `~/wiki`.
2. Kopiere den Inhalt dieses Pakets hinein: `SCHEMA.md`, `README.md`, `roadmap.md`, `Templates/`, `prozesse/`, `scripts/`.
3. Öffne Obsidian, wähle "Ordner als Vault öffnen", und nimm `~/wiki`.

**Woran du merkst, dass es geklappt hat:** Links in Obsidian siehst du deine Ordner und die Dateien `SCHEMA`, `README`, `roadmap`.

### Wo was ist, wenn du zum ersten Mal davorsitzt

- **Ganz links:** die Dateileiste. Oben ein Feld zum Suchen, darunter die Ordner, darunter die Notizen.
- **In der Mitte:** die geöffnete Notiz. Das ist ein Textfeld, du kannst sofort tippen.
- **Ganz rechts:** die rechte Seitenleiste. Dort stehen die Eigenschaften, also der Kasten mit den Feldern, wenn du sie eingeschaltet hast. Über das Symbol oben rechts (ein kleines Buch oder Zahnrad) findest du sie.
- **Oben links in der Leiste:** ein Symbol mit Punkten und Linien. Das ist der Graph, die Karte aller Verweise.
- **Befehlspalette:** `Strg+P`. Von dort erreichst du alles, ohne Menüs zu suchen. Merk dir diese zwei Tasten, das ist der schnellste Weg durch das Programm.

---

## Schritt 3: Die erste Notiz und der erste Link

**Warum:** Wikis funktionieren nicht über Ordner, sondern über Verweise. Du schreibst nicht "das gehört in den Ordner Kunden", du schreibst "das hängt mit jenem zusammen". Später findest du alles über den Verweis, auch wenn du den Ordner vergessen hast.

**Was du tust:**

1. Neue Notiz anlegen, nenne sie `test`.
2. Schreibe hinein: `Das ist ein Test. Verwandt mit [[README]].`
3. Klicke auf `[[README]]`.

**Woran du merkst, dass es geklappt hat:** Der Klick öffnet die README. Oben rechts in der Leiste findest du den Graph, dort sind jetzt zwei Punkte mit einer Linie.

**Wenn es hakt:** Wenn `[[README]]` als Text erscheint und nicht anklickbar ist, fehlt die Datei `README.md` im Ordner.

---

## Schritt 4: Der Kasten oben auf jeder Seite

**Warum:** Der Kasten heißt Frontmatter. Er sieht technisch aus, ist aber der Teil, den die KI und die Prüfskripte lesen. Dort steht, was für eine Art Seite das ist, wann sie entstanden ist, und ob sie schon geprüft wurde.

**Was du tust:** Öffne `Templates/prozess.md` und schau dir den Kasten zwischen den drei Strichen an. Die Felder: `title`, `created`, `type`, `domain`, `status`, `nachweis`.

Das Feld `nachweis` ist das wichtigste. `offen` heißt: diese Seite hat noch niemand gegengelesen. Sobald du sie bestätigt hast, steht dort ein Datum.

**Woran du merkst, dass es geklappt hat:** In Obsidian kannst du rechts die Eigenschaften anzeigen lassen. Du siehst die Felder als Liste, nicht als Text.

---

## Schritt 5: Versionierung, damit nichts verloren geht

**Warum:** Du wirst Seiten ändern, und manchmal wirst du eine Änderung bereuen. Git ist ein Gedächtnis für Änderungen: du kannst jederzeit sehen, was vor drei Wochen dastand, und zurück. Zusätzlich liegt eine Kopie bei GitHub, also außerhalb deines Rechners.

**Was du tust:**

1. Prüfen, ob Git da ist: `git --version`. Fehlt es, dann `sudo dnf install -y git`.
2. Im Ordner `~/wiki`: `git init` (einmalig).
3. `git add -A` und `git commit -m "Start"` (das ist der erste Schnappschuss).
4. Auf github.com ein **privates** Repository anlegen, zum Beispiel `wiki`.
5. Die beiden Zeilen, die GitHub dir anzeigt, ausführen (`git remote add …` und `git push …`).

**Woran du merkst, dass es geklappt hat:** `git log --oneline` zeigt deinen Commit, und auf GitHub siehst du die Dateien.

**Wenn es hakt:** Nach jedem größeren Arbeitsschritt wiederholst du `git add -A` und `git commit -m "kurze Beschreibung"`. Nur dann gibt es einen neuen Schnappschuss.

---

## Schritt 6: Die Prüfprogramme

**Warum:** Wenn du zwanzig Seiten geschrieben hast, merkst du nicht mehr, ob ein Verweis ins Leere zeigt oder ein Feld fehlt. Die Skripte merken es.

**Was sie tun, in einem Satz je Programm:**

| Programm | Was es prüft |
|---|---|
| `scripts/wiki_lint.py` | tote Verweise, fehlende Felder, Seiten ohne Verweis, falsche Quellenangaben |
| `scripts/wiki_index.py` | baut die Inhaltsübersicht `index.md` und die Zahlen in `overview.md` neu |
| `scripts/wiki_atlas.py` | zeichnet den Graphen als Datei, die Obsidian öffnen kann |
| `scripts/wiki_sources_check.py` | prüft ausführlich, ob Seiten und Quellen zusammenpassen |

**Was du tust:**

```bash
cd ~/wiki
python3 scripts/wiki_index.py
python3 scripts/wiki_lint.py
```

**Woran du merkst, dass es geklappt hat:** Der Lint endet mit lauter Nullen, zum Beispiel "Tote Links (0)". Alles andere ist eine Arbeitsliste.

**Wenn es hakt:** Ein roter Befund ist kein Defekt, sondern eine Aufgabe. "Tote Links (1)" heißt: eine Seite verweist auf etwas, das es nicht gibt. Die Zeile darunter sagt dir welche.

---

## Schritt 7: Die Anweisung in Hermes einhängen

**Warum:** Hermes ist bei dir schon installiert. Was fehlt, ist die Anweisung, die ihm sagt, wie er mit deinem Wiki arbeitet. Ohne sie schreibt er irgendwas. Mit ihr schreibt er Seiten in der Form, die deine Prüfskripte verstehen.

**Was du tust:**

1. Ordner anlegen: `mkdir -p ~/.hermes/skills/prozesse/prozess-inventar`
2. Die Datei dorthin kopieren, und zwar unter dem festen Namen `SKILL.md`:
   `cp SKILL-prozess-inventar.md ~/.hermes/skills/prozesse/prozess-inventar/SKILL.md`
3. Prüfen, dass Hermes sie kennt: `hermes skills list | grep prozess`
4. Hermes sagen, wo das Wiki liegt: *"Mein Wiki liegt in ~/wiki. Lies dort SCHEMA.md."*
5. Prüfen, dass es angekommen ist: *"Fasse in drei Sätzen zusammen, was in SCHEMA.md steht."*

**Woran du merkst, dass es geklappt hat:** `hermes skills list` zeigt den Eintrag `prozess-inventar`, und die Zusammenfassung von SCHEMA stimmt inhaltlich.

**Wenn es hakt:** Wenn `hermes skills list` den Eintrag nicht zeigt, liegt die Datei am falschen Ort oder heißt nicht `SKILL.md`. Der Dateiname ist Pflicht, nicht der Titel darin. Wenn Hermes allgemein antwortet statt aus der Datei, hat es sie nicht gelesen, dann den Pfad nochmal nennen.

---

## Schritt 8: Der erste Prozess

**Warum:** Das ist der eigentliche Zweck. Nicht das Wiki ist das Produkt, sondern die zehn Seiten, die darin stehen.

**Was du tust:** Du erzählst. Zum Beispiel:

> "Nimm das auf: wenn ein Kunde anruft und einen Termin will, frage ich zuerst, worum es geht, dann schlage ich zwei Termine vor, und wenn keiner passt, rufe ich eine Woche später zurück."

Hermes legt daraus eine Seite in `prozesse/` an und trägt sie in `prozesse/inventar.md` ein. Danach liest du die Seite gegen:

- Stimmen die Schritte?
- Fehlt etwas, das du immer machst?
- Steht etwas drin, das du nie gesagt hast?

Dann sagst du, was falsch ist, und am Ende: *"Die Seite stimmt, setz den Nachweis auf heute."*

**Woran du merkst, dass es geklappt hat:** Die Seite existiert, die Zeile im Inventar existiert, und `nachweis` steht auf einem Datum.

---

## Schritt 9: Was du regelmäßig anschaust

Drei Bildschirme, mehr nicht. Alles andere ist optional.

| Wann | Was | Warum |
|---|---|---|
| täglich, 2 Minuten | `prozesse/inventar.md` | Was ist aufgenommen, was hat noch `offen` |
| wöchentlich, 15 Minuten | Lint-Ausgabe | Wo ist die Verlinkung kaputt, welche Seite fehlt im Index |
| wöchentlich, 15 Minuten | `log.md` | Was wurde diese Woche geändert, und stimmt es |

Wenn du nur eine Sache regelmäßig machst, dann das Inventar. Es ist die einzige Übersicht, die dir sagt, wie weit du bist.

---

## Schritt 10: Die Gewohnheit

Drei Prozesse pro Woche reichen. Zwanzig auf einmal führen dazu, dass keine Seite gegengelesen wird, und ungelesene Seiten sind Vermutungen mit Datum.

Nach zwei Wochen hast du sechs Prozesse, die du bestätigt hast. Dann kannst du Hermes Fragen stellen wie: "Wie läuft das noch mal mit dem Angebot, wenn der Kunde keine Frist nennt?", und die Antwort kommt aus deinen Seiten, mit Fundstelle.

Was in dieser Zeit **nicht** passiert: keine Automatisierung, keine Mails, die von selbst rausgehen, keine Erinnerungen. Erst wenn die Seiten stimmen.

---

## Wenn etwas kaputt aussieht

| Symptom | Ursache | Was hilft |
|---|---|---|
| Lint meldet tote Verweise | ein Link zeigt auf eine Seite, die es nicht gibt | Seite anlegen oder den Link entfernen |
| Hermes findet das Wiki nicht | falscher Pfad | Pfad nennen, Hermes lesen lassen |
| Seite fehlt im Index | Index nicht neu gebaut | `python3 scripts/wiki_index.py` |
| Zwei Versionen derselben Seite | versehentlich doppelt angelegt | eine nach `_archive/` verschieben |
| Alles sieht plötzlich alt aus | Obsidian zeigt einen Cache | Obsidian neu starten |
