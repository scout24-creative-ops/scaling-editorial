# Magazin-Artikelpfade

Gilt für neue redaktionelle Artikel auf `site: "magazine"`. Der Writer liefert die
unveränderte Package-Rubrik und den Slug-Vorschlag als einzelnen Artikelnamen.
Das sichtbare Unterverzeichnis bestimmt ausschließlich der Publisher.

1. Löse die Package-Rubrik über `displayGroups` in [portal-config.json](portal-config.json)
   auf. Nimm den internen Slug des passenden `sites.magazine.placementTargets` und
   hänge den Artikelnamen an. Beispiel: Mieten → Immobilienmarkt →
   `/magazine/immobilienmarkt/mein-artikel`; Lifestyle →
   `/magazine/lifestyle/mein-artikel`. `/magazine` bleibt die News-Startseite.
   Bei fehlender oder unbekannter Rubrik oder ungültigem Vorschlag: gezielt klären,
   kein Standardpfad und kein Ersatz unter `www`. Nur ein Segment mit
   Kleinbuchstaben, Zahlen und einzelnen Bindestrichen zulassen. Einen älteren
   einteiligen Vorschlag mit führendem oder abschließendem Slash darfst du
   normalisieren; Domains, verschachtelte Pfade, Query und Fragment nicht übernehmen.
2. Ermittle die Prüfpfade mit
   `python3 scripts/resolve_magazine_article_route.py --category '<Rubrik>' --slug '<Slug-Vorschlag>'`.
   Wenn keine Skriptausführung verfügbar ist, wende die identische Konfiguration
   und Regel an und zeige die konkreten Prüfpfade im Arbeitsnachweis. Prüfe mit
   `get_lp_builder_page` und `site: "magazine"` alle drei exakten Slugs:
   den neuen Zielpfad, den alten flachen Pfad `/magazine/<artikelname>` und
   denselben Artikelnamen im jeweils anderen sichtbaren Bereich.
3. Nur ein ausdrückliches „LP Builder page was not found.“ für **jeden**
   Prüfpfad macht den geplanten neuen Zielpfad zum Create-Kandidaten.
   Ein Treffer an irgendeinem Pfad, auch ein archivierter Eintrag, sperrt
   die Neuanlage. Prüfe bei einer ausdrücklich beauftragten Fortsetzung
   Identität und bisherige Platzierungen; verwende nach eindeutiger Zuordnung
   die vorhandene Entry-ID, Site und URL. Bei Mehrdeutigkeit oder anderem
   Artikel mit gleichem Slug klären. Keine Dublette, keine Wiederherstellung
   archivierter Inhalte und keine automatische Umbenennung. Technische,
   Zugriffs- und Netzwerkfehler sind keine Nicht-gefunden-Nachweise.
   Die optionalen Skriptstatuswerte `found`, `not-found` und `unverified`
   klassifizieren Tool-Ergebnisse, ersetzen aber keine CMS-Abfrage oder Freigabe.
4. Lies den gespeicherten Artikel mit gleicher Site vollständig zurück.
   Baue Teaser, Weiterlesen-Links und Dokumentationsverweise auf die tatsächlich
   bestätigte Ziel-URL beziehungsweise den bestätigten internen Slug, nicht auf
   den Writer-Vorschlag. Für einen relativen Magazin-Link wird ausschließlich
   das interne Präfix `/magazine` entfernt. Für eine auszugebende Vorschau
   verwende nur den tatsächlich vom CMS zurückgegebenen Link.

Bei normalen Bestandskorrekturen behalten Artikel ihre tatsächliche URL, auch
wenn sie noch flach ist. Diese Regel migriert keine Artikel und ändert weder
die Auswahl noch Reihenfolge von bestehenden Artikeln und Teasern oder
Weiterleitungen.
