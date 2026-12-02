# spielerplus-mcp

[English](README.md) · [Home-Assistant-Integration](https://github.com/FabusMingAI/ha-spielerplus)

Eigenständiger, lesender MCP-Server für private SpielerPlus-Kalender. Benötigt
Python ab 3.11 und einen MCP-Host mit lokalem stdio. Home Assistant wird nicht benötigt.

## Installation

```bash
git clone https://github.com/FabusMingAI/spielerplus-mcp.git
cd spielerplus-mcp
python3 -m venv .venv
.venv/bin/python -m pip install ./packages/client .
```

Beide Pakete gemeinsam installieren: `spielerplus-client` ist noch nicht auf PyPI.
Alternativ beide Wheels aus demselben GitHub-Release herunterladen und gemeinsam
mit `python -m pip install /pfad/zum/client.whl /pfad/zum/mcp.whl` installieren;
dabei die tatsächlichen vollständigen Dateinamen verwenden.

## Einrichtung

Im MCP-Host den absoluten Pfad zu `.venv/bin/spielerplus-mcp` als Befehl eintragen.
`SPIELERPLUS_CALENDARS` enthält ein JSON-Objekt aus Anzeigenamen und privaten
Kalender-URLs. `SPIELERPLUS_TIMEZONE` ist optional, Standard `Europe/Berlin`.
Ein vollständiges Konfigurationsbeispiel steht im [englischen README](README.md#configure-your-mcp-host).
Die Datei `.env` wird nicht automatisch geladen. Den privaten Link in SpielerPlus
unter Termine → Terminliste → Kalender → Kalender abonnieren kopieren; ein
Kalenderabonnement kann SpielerPlus Premium voraussetzen.

## Funktionsumfang und Grenzen

- `list_teams`: konfigurierte Kalendernamen; ohne Konfiguration eine leere Liste.
- `list_events(days_ahead=30, team="")`: laufende und kommende Termine,
  maximal 365 Tage und 30 konfigurierte Kalender. Abgesagte Termine werden ausgefiltert.
- Ausgabe: Team, UID, Titel, Beginn/Ende mit Zeitzone, Ganztagsstatus, Ort,
  Beschreibung, Status, abgeleiteter Termintyp, gefilterter Terminlink und Koordinaten.
- Jeder Aufruf lädt die ausgewählten Kalender neu. Ein Fehler eines ausgewählten
  Feeds lässt den gesamten Aufruf fehlschlagen. Antworten über 5 MB, Weiterleitungen
  und unvollständige Kalender werden abgelehnt.
- Keine MCP-Tools für Kontoanmeldung oder Teilnahme; der gemeinsame Kern enthält
  dafür den experimentellen, lesenden Adapter der HA-Integration.
- Keine Zu-/Absagen, Nachrichten oder Terminänderungen. Kein Remote-Gateway und
  keine automatische ChatGPT-Anbindung.

Kalender-URLs sind Zugangsdaten. Nur lokal im MCP-Host hinterlegen, nie in Git,
Screenshots oder Issues. Das Projekt ist unabhängig und inoffiziell.

## Entwicklung und Migration

Die Quellinstallation muss im Repository-Verzeichnis erfolgen. Danach funktioniert
der installierte Server unabhängig vom Arbeitsverzeichnis. Entwickler installieren
`python -m pip install -r requirements-dev.txt` und führen `python -m pytest -q` aus.

[Architektur](docs/ARCHITECTURE.md) · [Migration](docs/MIGRATION.md) ·
[Sicherheit](SECURITY.md) · [Beitragen](CONTRIBUTING.md) · [MIT-Lizenz](LICENSE)
