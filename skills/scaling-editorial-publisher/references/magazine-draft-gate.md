# Pflichtprüfung für reguläre Magazin-Entwürfe

Gilt bei Neuanlage, bei vollständiger Überarbeitung und beim Nachziehen des betroffenen Entwurfsschritts. Ergänzt die Prüfungen für Titel, Ladeverhalten, Bildrollen, Listen und Quelllinks. Kein Anlass, eine enge Bestandskorrektur auszuweiten oder ältere Entwürfe neu anzulegen. Kein Publish, keine Änderung an Rechten und keine Migration von URLs.

## Vor dem ersten CMS-Write

1. **Hinweis:** Genau einmal den festen Hinweis als eigener, sichtbarer Block direkt vor dem Quellenblock, auf derselben DOM-Ebene. Füge bei Bedarf einen eindeutigen ID-Wert statt des Beispiels ein. Belasse individuelle methodische Einschränkungen im Artikeltext. Nicht mit dem Quellenblock oder einer Bildunterschrift vermischen.

   ```html
   <aside class="lpb-editorial-article__sources" role="note" aria-labelledby="artikel-stand-einordnung">
     <h2 id="artikel-stand-einordnung" class="font-heading-small-bold">Hinweis zu Stand und Einordnung</h2>
     <p class="font-body-medium-regular">Dieser Beitrag dient der allgemeinen Information und gibt den Wissensstand zum angegebenen Veröffentlichungs- oder Aktualisierungsdatum wieder. Spätere Entwicklungen können die dargestellten Informationen verändern. Genannte Daten und Studien beziehen sich auf die jeweils ausgewiesenen Zeiträume; angekündigte Vorhaben sind von bereits geltenden Regelungen zu unterscheiden. Die Inhalte ersetzen keine individuelle Rechts-, Steuer- oder Finanzberatung.</p>
   </aside>
   ```

2. **Tabellen:** Zähle die gelieferten Tabellen im Article Package, nicht im erzeugten HTML. Verwende den exakten COSMA-Aufbau aus [portal-ux.md](portal-ux.md#tabellen-im-artikeltext). Vergleiche Titel, Kopfzellen, Zeilen, Zahlen, Einheiten, Quellenbezüge und Reihenfolge mit dem Package. Links bündig in Spalte eins; numerische Spalten wie im Package ausrichten. Keine eigenen `lpb-editorial-table`-Klassen oder CSS. Keine Tabelle erfinden oder weglassen.
3. **Weiterlesen:** Nutze echte Artikel aus den frisch gelesenen Magazinübersichten, ggf. danach die andere sichtbare Rubrik lesen. Prüfe Ziel, Headline und tatsächlich hinterlegtes 480×270-WebP; eine vorhandene korrekte kompakte Karte kann als Datenquelle dienen. Schließe aktuelle Story, Dubletten, graue Platzhalter und ungeprüfte Links aus. Nimm zuerst thematisch passende Artikel, bis zu fünf. Sind es weniger als drei, fülle auf drei mit den neuesten geeigneten übrigen Magazinartikeln auf, ohne fachliche Nähe zu behaupten. Es ist kein Referenzlink der Autorin erforderlich. Externe Hub-Teaser bleiben außerhalb dieses Standards. Sind tatsächlich weniger als drei verifizierte Ziele mit passenden Bildern verfügbar, vor dem Write den konkreten Mangel nennen, nicht leer speichern oder Karten erfinden.
4. **Suche:** Direkt darunter genau vier Karten des passenden festen Presets aus [sidebar-search.json](sidebar-search.json). Bei Artikeln mit klarem Mieter-/Mietbezug `mieten`, bei Kauf-/Eigentümerbezug oder unklarer Zuordnung `kaufen`. Verwende Reihenfolge, Texte, Links und WebP-URLs aus dem Preset unverändert; die Motive sind Illustration, keine behaupteten Inserate. Keine Bild-URL bei der Autorin nachfragen. Nutze für beide Blöcke die bestehende kompakte kanonische Sidebar-Karte mit 128×72, dekorativem Alttext und Lazy Loading.

5. **Autoren-Overlay:** Bei Inga oder Julia im HTML einen Namensbutton, seinen zugeordneten Dialog und darin beide korrekten Links gemäß [author-dialog.md](author-dialog.md) prüfen. Ein direkter Namenslink, nur ein Profil-Link oder Links zur anderen Autorin bestehen die Prüfung nicht. Für die explizite Team-Autorenschaft bleibt die Zeile statisch ohne Dialog und Profile. Bei fehlendem Nachweis kein CMS-Write.

Lege die vollständige HTML-Nutzlast als unveränderte Vorprüfdatei ab. Wähle die passenden Argumente aus dem Package und der tatsächlichen Artikelidentität:

```bash
python3 scripts/check_magazine_launch.py --html /absolute/preflight.html --article-path /echter-artikel/ --search kaufen --table-count 1
```

**Sperre:** Nur Exitcode 0 erlaubt den Draft-Write. Bei fehlendem Skript/Preset oder fehlender Ausführbarkeit nicht auf ein manuelles „sieht gut aus“ ausweichen. Melde genau, was fehlt. Ein freies Tool-Schema ist keine bestandene Prüfung.

## Rücklesen und Abschluss

- **Artikel:** Vollständig mit identischer Entry-ID und Site lesen. Wiederhole die Prüfung mit der zurückgelesenen Datei und `--expected-html /absolute/preflight.html`, denselben Argumenten und den bestehenden Artikel-, Quellen- und Rollenprüfungen. Prüfe auch den Autoren-Overlay aus Punkt 5 erneut im gespeicherten Artikel, nicht nur in den Metadaten. Bewahre den tatsächlichen Vorschau-Link aus dem CMS-Ergebnis sofort auf und gib ihn auch bei späterem Teilfehler aus. Wenn keiner zurückgegeben wurde, sage das ausdrücklich statt einen zu erfinden.
- **News und Rubrik:** Beide getrennt schreiben und vollständig zurücklesen; beim Wiederaufnehmen nur offene Arbeit an derselben Story. Bei regulärer Platzierung vorhandene Start-/Rubrikkomposition und Artikelbestand erhalten; keine bereits entfernten Zusatzmodule, Demo-Hinweise oder leeren Beispielreihen aus historischen Beispielen zurückholen. Die jeweilige Launch-Sandbox-Seite vor dem Write als Maßstab nehmen. Führe für den vollständigen Platzierungsnachweis denselben Check mit zusätzlich `--news-html /absolute/news-readback.html --rubric-html /absolute/rubric-readback.html` aus. Einmal pro Übersicht ist Pflicht; diese Prüfung ersetzt weder den unabhängigen Rollencheck noch den Vergleich des übrigen Bestands je Ziel.
- **Scout Wiki:** Produktionsakte und Signalregisterzeile nach [wiki-production-records.md](wiki-production-records.md) speichern und separat zurücklesen. Bereits zugeordnete Akte/Signal-ID wiederverwenden. Fehlt Zugang, ein benötigtes Package oder eine bestätigte Rückleseprüfung, konkret als offen melden. Keine neue CMS-Seite, kein Publish und keine Publish-Rechte als „nächster Schritt“ anfordern.
- **Immer ausgeben:** Artikelstatus + tatsächlicher Vorschau-Link (oder nicht geliefert), News-Teaser, Rubrik-Teaser, Akte, Signalregister. Diese fünf Ergebnisse zählen einzeln. Nur „fertig“ sagen, wenn alle vom Auftrag verlangten Ergebnisse bestätigt sind. Sonst gespeicherte Teile behalten und die fehlenden Schritte benennen. Die Autorin muss Vorschau und Wiki nicht separat beauftragen.

Der lokale Check prüft HTML-Struktur und Linkanzahl, nicht Berechtigungen, tatsächliche Netzwerkverfügbarkeit, redaktionelle Relevanz oder Wiki-/CMS-Speicherung. Diese werden nur durch die entsprechenden Leseergebnisse bestätigt.
