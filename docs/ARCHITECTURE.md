# Architektur / Architecture

Zwei eigenständig installierbare Projekte, ein gemeinsamer Python-Kern:

```text
spielerplus-mcp repository
  packages/client/spielerplus_client  --> client wheel (spielerplus-client)
  spielerplus_mcp                     --> MCP wheel (spielerplus-mcp)
             | pinned reviewed source commit + SHA-256
             v
ha-spielerplus repository
  custom_components/spielerplus/_vendor/spielerplus_client
  custom_components/spielerplus      --> HACS integration
```

HA und MCP kommunizieren nicht miteinander. Beide lesen SpielerPlus direkt.
Der Kern importiert weder Home Assistant noch MCP. Er enthält das Ereignismodell,
ICS-Parsing, Kalender-URL-Prüfung, Termin-Klassifizierung, Änderungserkennung und
den experimentellen lesenden Konto-/Teilnahmeadapter. Transport und Lebenszyklus
für die Kalenderabfrage bleiben in den jeweiligen Anwendungen: HA verwendet seinen
geteilten asynchronen Coordinator, MCP lädt synchron pro Tool-Aufruf.

## Warum eine gebündelte Kopie in HA?

Der gemeinsame Client ist noch nicht auf PyPI veröffentlicht. HACS verteilt nur die
Integration; ein zusätzlich laufender Server oder manuelle pip-Schritte in Home
Assistant sollen nicht nötig sein. Deshalb wird der Kern unter `_vendor` mitgeliefert.
Das ist eine automatisch übernommene Kopie mit einer gepflegten Quelle, keine zweite
unabhängig entwickelte Implementierung. Die MIT-Lizenz liegt beim Bundle.

`_vendor/client-lock.json` dokumentiert Quellrepository, Git-Commit, Client-Version
und SHA-256 jedes Python-Moduls. Der Validator und CI erkennen Abweichungen.
Die Datei pinnt den geprüften Quellstand; es gibt beim HA-Start keinen Code-Download.
Die Wrapper `events.py`, `attendance.py`, `account.py` und `config_helpers.py`
erhalten die bisherigen HA-Importpfade. Kalender-Domain und Unique-IDs bleiben stabil.

## Kern aktualisieren

1. Änderung mit Tests im MCP-Repository unter `packages/client` implementieren.
2. Client-Version und bei Bedarf MCP-Abhängigkeit anpassen; Pakete bauen und prüfen.
3. Einen sauberen, geprüften Client-Commit auschecken.
4. Im HA-Repository ausführen:

   ```bash
   python scripts/vendor_client.py --source /absolute/path/to/spielerplus-mcp
   python scripts/validate_repository.py
   python -m pytest -q
   ```

5. Bundle-Diff und Lock prüfen, HA-Laufzeittests sowie HACS/Hassfest ausführen und
   ein eigenes HA-Release erstellen. Ein MCP-Release erzwingt kein HA-Release.

Nicht direkt unter `_vendor` editieren. Die Version wird beim Import aus dem Paket
gelesen; der SHA-256-Abgleich sichert den tatsächlich übernommenen Inhalt.

## Versionen und spätere Entwicklung

HA startet nach der Aufteilung mit 0.4.0, MCP und Client mit 0.1.0. Die drei
Paketversionen sind unabhängig. Der Client liegt bewusst im MCP-Repository,
sodass vorerst nur zwei GitHub-Repositories gepflegt werden. Eine spätere
Veröffentlichung des Clients auf PyPI kann das HA-Bundle ablösen, sobald die
HA-Installation samt Abhängigkeiten geprüft ist. Dafür ist kein Laufzeit-MCP nötig.

## English summary

The MCP repository owns a separately buildable, framework-independent client.
MCP depends on its pinned package version; HA vendors the same reviewed source
with a commit/hash lock and MIT license. HA does not depend on a running MCP server.
Update the canonical source first, import a clean commit with the vendor script,
and run both parser and HA runtime tests. Each product releases independently.
