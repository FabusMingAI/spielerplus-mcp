# spielerplus-client

Framework-independent read-only calendar parser, URL validation and experimental
account adapter shared by `spielerplus-mcp` and `ha-spielerplus`.
Canonical source: `packages/client/spielerplus_client` in this repository.

Install from a checkout with `python -m pip install ./packages/client`.
This package is not currently published on PyPI. Release builds provide a wheel.
Home Assistant bundles an audited copy; see the HA repository's migration guide.

`events.parse_calendar(raw, start, end, timezone)` returns typed `Event` records.
`events.upcoming(events, now)` excludes cancelled/expired records.
`config_helpers.normalize_subscription(value)` validates official HTTPS ICS URLs.
`account.SpielerPlusAccount` provides experimental read-only account access.
Always close its session with `await client.async_close()`.
No Home Assistant or MCP imports are required. See the root README and SECURITY.md
in the source repository for access limitations and private URL handling.
