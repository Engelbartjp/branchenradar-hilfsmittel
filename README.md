# Branchenradar Hilfsmittel

Nachrichten, Zahlen, Gesetzesverfahren und Fristen für Sanitätshäuser und Orthopädietechnik in Sachsen.

Die Seite liegt in `docs/index.html` und läuft über GitHub Pages (Branch `main`, Ordner `/docs`).

## Pflege

Neue Meldungen kommen in den Block `<script type="application/json" id="news">`, eine Zeile je Meldung, die wichtigste zuerst:
`d` Datum, `e` Ebene, `s` Stand (Gilt, Beschlossen, Geplant), `a` Bereiche (Laden, Werkstatt, Reha, Homecare), `t` Titel, `x` Text, `f` Gefordert (optional), `b` Für den Betrieb, `r` Rechenbeispiel (optional), `q` Quellen.

Im letzten Skript stehen: `D` Fristen, `P` Verfahren, `V` Kassenverträge, `G`, `B`, `PG`, `K`, `H` Zahlen der Grafiken, `S` Quellen.

Die Einschätzungen und Rechenbeispiele sind redaktionell und keine Rechtsberatung.
