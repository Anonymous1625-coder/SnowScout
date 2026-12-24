# SnowScout

SnowScout zeigt, welches Schweizer Skigebiet sich in den nächsten 7 Tagen am meisten lohnt. Die App vergleicht Schnee und offene Pisten (40 %), Wetter (40 %) und Ticketpreis (20 %). Wer einen Wohnort eingibt, sieht auch die Fahrzeit. Lange Anfahrten geben einen Abzug.

## Einrichten

1. Den Ordner `app`, den Ordner `daten` und `README.md` ins Repository hochladen (**Add file → Upload files**).
2. **Settings → Pages** öffnen und bei **Source** die Option **GitHub Actions** wählen. Im Gratis-Konto muss das Repository dafür öffentlich sein.
3. Unter **Actions** auf **set up a workflow yourself** klicken, den Namen `aktualisieren.yml` eintragen, den Zeitplan einfügen und mit **Commit changes** speichern. Der erste Lauf startet dann von selbst.

Danach steht die Adresse der App unter **Settings → Pages**.

**Auf das iPhone legen:** Adresse in Safari öffnen, auf Teilen tippen, dann «Zum Home-Bildschirm».

## So bleibt die App aktuell

GitHub holt die Daten viermal am Tag und stellt die App neu bereit. Von Hand muss nichts ersetzt werden. Fällt eine Quelle aus, bleibt der letzte Stand in der App, und GitHub meldet einen Totalausfall per E-Mail.

Einmal im Jahr von Hand prüfen: die festen Tarife in `daten/gebiete.py`. Die Tarife für Pizol und die Jungfrau Ski Region sind dort nur bis Ende Januar 2027 pro Tag eingetragen.

## Ordner

| Ordner | Inhalt |
|---|---|
| `app/` | Die App selbst |
| `daten/` | Programme, die Wetter, Schnee, Lawinenlage, Preise und Pisten holen |
| `daten/anreise/` | Einmalige Berechnung der Fahrzeiten |
| `.github/workflows/` | Zeitplan für GitHub |

`python3 daten/update.py` holt die Daten von Hand. Zusätzliche Pakete sind nicht nötig.

## Datenschutz

Alter, Wohnort, Skigebiete und Rabatte bleiben auf dem Gerät. Die App hat kein Konto und kein Tracking und lädt nichts von fremden Servern. Wie jeder Webserver sieht GitHub beim Öffnen die IP-Adresse.

## Quellen

- Wetter: [MeteoSchweiz](https://www.meteoswiss.admin.ch/)
- Schnee und Lawinenbulletin: [SLF](https://www.slf.ch/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- Offene Pisten: [Schweiz Tourismus](https://snow.myswitzerland.com/schneebericht/)
- Ticketpreise: Websites der Bergbahnen
- Strassennetz, Ortschaften und Geländemodell: © [swisstopo](https://www.swisstopo.admin.ch/)
- Schrift: Geist, [SIL Open Font License](app/fonts/OFL-Geist.txt)

Alle Angaben ohne Gewähr. Vor der Abfahrt beim Skigebiet nachsehen, was offen ist, und abseits der Pisten das Lawinenbulletin lesen.
