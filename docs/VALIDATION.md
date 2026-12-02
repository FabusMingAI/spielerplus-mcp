# Validation on Mireia — 2026-12-02

## Local results

- Host: Mireia, Linux/aarch64; local Python 3.13.5.
- MCP/shared client: 78 tests passed, including URL checks, recurrence, cancellation,
  size limits, sanitized HTTP failures, account transport isolation and real stdio.
- HA pure tests: 62 passed, including vendor-lock tamper detection and stable identities.
- HA runtime: 21 passed inside the existing Home Assistant 2026.10.1 aarch64 test
  container: 7 coordinator/entity, 8 account and 6 family/configuration tests.
- Both client and MCP built as wheel and source distributions. Both wheels installed
  into a fresh venv; a real MCP client initialized the installed server from outside
  the source checkout, listed tools, called both tools and checked unknown-team errors.
- MCP lint, metadata, source independence, dependency pins, relative links and
  private-URL scan passed. GitHub CI passed on Python 3.11, 3.12 and 3.13.

## Existing HA test instance upgrade

The separate SpielerPlus test instance on Mireia (port 8125) was upgraded from 0.3.0
to 0.4.0 after a full stopped-container configuration backup. The unrelated HA test
instance and production HA were not changed. The backup remains private on Mireia.

After startup completed and refresh buttons were pressed through HA's API:

| Check | Before | After |
|---|---:|---:|
| Existing integration entries | 2 | 2 |
| Registered/enabled entities | 26 | 26 |
| Entities present in the state machine | 26 | 26 |
| Calendar entities | 2 | 2 |
| Unavailable entities | 7 | 7 |
| Connection diagnostics reporting on | 3 | 3 |

SHA-256 comparisons confirmed unchanged config-entry IDs, entity IDs, unique IDs and
device IDs. Existing unavailable entities were already unavailable before migration;
this check establishes no regression, not complete upstream attendance coverage. No
SpielerPlus errors or tracebacks were found in the startup log check.

The first readiness probe ran before all entities had loaded. Rechecking after startup
completed passed; no production code change was needed for that timing condition.

## Live MCP smoke test

The installed MCP/client wheels were started via a real stdio client outside the
checkout. Private URLs from the existing HA test configuration were supplied only
in process memory. `list_teams` and `list_events(days_ahead=7)` succeeded for the
two configured calendars, returning four event records. No private URLs, team names
or event contents were printed or included in this report.

## Limits

Synthetic tests cover account failures, redirects and isolation. This migration does
not claim exhaustive live coverage of optional attendance, pagination or additional
login challenges. No RSVP writes or event changes were performed. UI layouts were
not changed by this split; the checks focus on package installation, protocol, HA
runtime, live refresh and preserved identifiers.
