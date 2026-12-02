# Migration: spielerplus-bridge → ha-spielerplus + spielerplus-mcp

## Bestehende Home-Assistant-Installation

Das bisherige Repository wird in `ha-spielerplus` umbenannt. Git-Historie, Issues
und bisherige Releases bleiben beim HA-Projekt. GitHub leitet die alte Adresse um;
für neue Installationen und eigene Git-Remotes die neue Adresse verwenden.

1. Vollständiges HA-Backup erstellen; bei manueller Installation insbesondere
   `/config/custom_components/spielerplus` sichern. Backups enthalten möglicherweise
   private URLs und Kontodaten und gehören nicht in Git.
2. In HACS prüfen, ob das Repository bereits unter dem neuen Namen erscheint.
   Falls nötig den Custom-Repository-Eintrag auf
   `https://github.com/FabusMingAI/ha-spielerplus` aktualisieren. Die HA-Integration
   selbst nicht löschen. Bei HACS-Duplikaten zuerst den bestehenden Download prüfen.
3. Version 0.4.0 herunterladen und Home Assistant neu starten. Manuell den kompletten
   Ordner `custom_components/spielerplus` ersetzen, damit auch `_vendor` enthalten ist.
4. Unter Einstellungen → Geräte & Dienste die vorhandenen Kalender, Diagnose- und
   Teilnahmesensoren prüfen. Kalender aktualisieren und das bestehende Dashboard öffnen.

Die Domain bleibt `spielerplus`. Bestehende Config Entries, gespeicherte private URLs,
Mitgliedschaften, Kalender-Unique-IDs und Entity-IDs werden nicht migriert oder neu
angelegt. Keine neue Integration einrichten und keine Entitäten löschen. YAML-Dashboards
und Automationen verwenden weiter die vorhandenen Entity-IDs. MCP ist nicht erforderlich.

Die Anzeige bleibt „SpielerPlus Calendar“, der HACS-Projektname lautet nun
„SpielerPlus“. Die alten Versionen bis 0.3.0 bleiben historische Bridge-Releases.

## Bisheriger MCP-Server

1. Neue Quellen von `https://github.com/FabusMingAI/spielerplus-mcp` klonen.
2. Eine neue virtuelle Umgebung anlegen und aus dem neuen Repository-Verzeichnis
   `python -m pip install ./packages/client .` ausführen.
3. Im MCP-Host nur den Programmpfad auf `.venv/bin/spielerplus-mcp` ändern.
   `SPIELERPLUS_CALENDARS` und `SPIELERPLUS_TIMEZONE` privat übernehmen.
4. MCP-Host neu starten; `list_teams` und `list_events` prüfen. Erst dann alte Umgebung entfernen.

Die Tool-Namen und bisherigen Ausgabefelder bleiben erhalten. Zusätzliche Metadaten
kommen hinzu. Abgesagte Termine werden jetzt wie in HA ausgefiltert; unvollständige
Kalender führen zu einem Fehler. Es gibt weiterhin nur lokale stdio-Anbindung.

## Rückweg

Bei Problemen den gesicherten Integrationsordner oder Version 0.3.0 wiederherstellen
und HA neu starten. Die Aufteilung verändert das Config-Entry-Schema nicht. Beim MCP
auf den bisherigen Programmpfad samt alter Umgebung zurückstellen. Einen Rollback
immer mit Kalenderabruf und bestehenden Automationen prüfen.

## English

The old repository is renamed to `ha-spielerplus`, preserving its history. Back up HA,
update the HACS custom repository if needed, install 0.4.0 and restart. Keep the existing
`spielerplus` integration, config entries and entities. Manual installations must copy
the entire integration directory, including `_vendor`. MCP moves to its own repository:
install both local packages into a fresh venv and change the MCP host command path;
keep private environment settings. Tool names/fields remain compatible, with added
metadata and corrected cancellation handling. Restore 0.3.0/the previous venv to roll back.
