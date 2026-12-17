# wsc-public

Warteschlange für die Instagram-Posts von @thefke.

Das Repo ist öffentlich, weil Instagram die Bilder über eine öffentliche URL abholt. Hier liegt nichts, was nicht ohnehin gepostet wird.

## So läuft es

- `queue/`: geplante Beiträge, je ein Ordner mit `image.jpg` und `post.json`.
- `posted/`: veröffentlichte Beiträge, mit Media-ID und Zeitpunkt.
- `plan/`: vorbereitete Posts zum Hochladen von Hand, je Tag ein Ordner mit Bildern und `caption.txt`. Wird nie automatisch gepostet. Nach jeder Änderung an `plan/` oder `queue/` `python3 tools/plan_index.py` laufen lassen (nach jedem Lauf von `Publish` macht das der Workflow selbst), das schreibt `plan/index.json` für die Seite `why-so-curious.com/studio/posts/`. Feld `slot`: `auto`, wenn ein `post.json` in `queue/` oder `posted/` per `plan` auf den Ordner zeigt (die Seite zeigt dann „Läuft automatisch“), sonst `hand`. Weicht die README eines Plan-Posts davon ab, warnt das Skript, es gilt `queue/`.
- Captions mit Büchern enden ab 17.11.2026 vor den Hashtags mit „Books from this post: link in bio.“ Der Bio-Link geht auf `why-so-curious.com/en/ig/`, dort stehen die Bücher jedes Posts. `plan_insert.py` setzt die Zeile selbst, Posts ohne Bücher bekommen `"bio": false`.
- Workflow `Publish`: postet den nächsten fälligen Beitrag und verschiebt ihn nach `posted/`. Höchstens ein Post pro Lauf. Gestartet wird er zur festen Uhrzeit je Wochentag plus eine Minute von einer geplanten Funktion der Website, der GitHub-Zeitplan um 13:07 holt nach. Scheitert ein Lauf, schickt GitHub eine Mail.
- Sprachsperre (seit 27.11.2026): @thefke postet nur Englisch, deutsche Texte gehören auf @thomas.hefke. `tools/sprache.py` erkennt deutsche Captions ohne Pakete (Funktionswörter und Umlaute gegen englische, Hashtags und Text in Anführungszeichen zählen nicht, damit deutsche Buchtitel und Zitate eine englische Caption nicht kippen). `publish.py` bricht vor jeder Anfrage an Instagram ab, `queue_plan.py`, `enqueue.py`, `plan_insert.py` und `plan_add.py` nehmen eine deutsche Caption nicht an. Ganzen Bestand prüfen: `python3 tools/sprache.py`, Tests: `python3 tools/test_sprache.py`.
- Sperre für Internes (seit 17.12.2026): Hier liegt nur, was ohnehin gepostet wird, dazu die Werkzeuge. `tools/intern.py` findet Namen privater Repos und interner Projekte (nur als Hash im Skript), Links auf Claude-Sessions und Artifacts, Dateinamen vom Handy, lokale Pfade, Zugangsschlüssel und Finanzbegriffe. Der Workflow `Intern` prüft jeden Push und Pull Request, ein Fund lässt ihn scheitern, und GitHub mailt. `plan_add.py`, `plan_insert.py`, `queue_plan.py` und `enqueue.py` nehmen eine Caption mit Fund nicht an. Entscheidungen, Tests und Auswertungen zum Plan gehören nicht hierher. Ganzen Bestand prüfen: `python3 tools/intern.py`, Tests: `python3 tools/test_intern.py`, neuer Begriff: `python3 tools/intern.py --hash <begriff>`. Eine Zeile, die bewusst durch soll, trägt `intern: ok`.
- Workflow `Refresh Token`: erneuert den Instagram-Token am 1. und 15. des Monats.

## Beitrag anlegen

```
pip install pillow
python3 tools/enqueue.py export.png --at 2026-10-05T07:30 --caption caption.txt --slug phone
```

Ohne Zeitzone gilt Berliner Zeit. Das Bild darf PNG oder JPEG sein, es landet als JPEG in `queue/`.

Einen geplanten Beitrag stoppen: Ordner aus `queue/` löschen und pushen.

## Einrichtung

Secrets unter Settings, Secrets and variables, Actions:

- `META_TOKEN`: Systemnutzer-Token aus dem Business Manager. `Publish` und `Live` nutzen es, `Publish` findet die Konto-ID von @thefke selbst über `me/accounts` (seit 19.11.2026).
- `IG_USER_ID`, `IG_ACCESS_TOKEN`, `GH_PAT`: nicht mehr gebraucht. Der Instagram-Login-Token war nie gültig, der Workflow `Refresh Token` ist am 23.11.2026 entfernt. Die Secrets löscht Thomas in den Einstellungen.

Test ohne Risiko: Actions, `Publish`, „Run workflow“ mit Modus `pruefen`. Das baut den nächsten Beitrag bei Instagram als Container, ohne ihn zu veröffentlichen.

## Morgen-Posts nachfüllen

Der Früh-Slot postet automatisch. Läuft die Queue aus, füllt eine Claude-Session nach dem Skill `morgen-posts-thefke` nach: Themen aus den starken Mustern im Wochenbericht, Post-Dateien und Rendern unter `tools/social/` im Website-Repo, dann zwei Werkzeuge hier.

- `tools/morgen_pruefen.py <captions-ordner> <slug> …`: Bücher gelesen und einmal je Post, kein Em-Dash, keine Ausrufezeichen, Caption englisch, jedes Zitat wörtlich in `books.json` oder im Vault. Braucht die beiden Geschwister-Repos mit Post-Dateien und Vault, Pfade oben in `tools/morgen_pruefen.py`.
- `tools/morgen_vorschau.py <spec.json> <ausgabe.html>`: Vorschau aller Slides und Captions für Thomas' Freigabe, als privates Artifact. Nie ins Repo, das Repo ist öffentlich.

Nach dem Ja: `tools/plan_add.py` mit `"slot": "frueh"`, `tools/queue_plan.py <ordner> … --apply`, `tools/plan_index.py`, Slugs in `plan/muster.json`.

## Wochenbericht: was Reichweite und Follower bringt

`plan/insights.json` zeigt je Post Reichweite, Views, Saves, Shares und neue Follower, dazu die Auswertung je Themenmuster, Früh-Slot gegen von Hand und je Kalenderwoche (`tools/insights.py`, seit 26.11.2026). Die Seite `/studio/` auf why-so-curious.com liest sie.

- Der Workflow `Insights` schreibt sie montags früh neu, von Hand über „Run workflow“. Das Secret `META_TOKEN` braucht dafür das Recht `instagram_manage_insights`.
- Welcher Post zu welchem Muster gehört, steht in `plan/muster.json`. Neue Slugs dort eintragen, sonst zählen sie als „offen“. Teile einer Reihe (`-2`, `-3`) zählen automatisch zur Reihe.
- Gezählt werden nur Feed-Posts ab drei Tagen Alter. Reels liefern bei Instagram keine Follower-Zahl.
- Die Zahlen sind öffentlich, weil das Repo öffentlich ist (Entscheidung Thomas, 26.11.2026).

## Live-Liste für die Bio-Link-Seite

`plan/live.json` sagt, welche Plan-Posts auf @thefke wirklich live sind, mit Zeitpunkt und Link (`tools/live.py`). Die Seite `/en/ig/` auf why-so-curious.com liest sie, damit dort steht, was auf Instagram zu sehen ist, auch wenn vom Plandatum abweichend gepostet wird.

- Stündlich schreibt sie der Workflow `Live`, sobald das Secret `META_TOKEN` gesetzt ist (Systemnutzer-Token, einmal von Thomas eintragen). Bis dahin hilft nur ein Lauf von Hand in einer Claude-Session (`python3 tools/live.py`, der Proxy setzt dort das Token ein).
- Fehlt ein Post in der Liste, zeigt die Seite ihn ab seinem Plandatum.
