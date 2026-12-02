# Changelog

## 0.1.0

- Extract the standalone local stdio MCP server from SpielerPlus Bridge 0.3.0.
- Ship the framework-independent `spielerplus-client` 0.1.0 as a separate wheel.
- Share calendar parsing, URL validation and read-only account adapter with HA.
- Exclude cancelled events and reject truncated calendars consistently with HA.
- Preserve existing MCP fields and add event metadata from the common model.
- Add isolated wheel-install, transport and real stdio protocol tests.
