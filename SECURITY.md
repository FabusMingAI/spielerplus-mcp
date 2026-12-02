# Security

Private subscription URLs grant calendar access. Keep them out of source control,
logs, issue reports and screenshots. Supply them privately via the host environment.
Only the official HTTPS ICS endpoint is accepted. Redirects are disabled, cumulative
responses are limited to 5 MB and incomplete calendars are rejected.
HTTP request INFO logging is suppressed; transport errors are sanitized before
reaching MCP clients. Do not enable HTTP debug logging with real credentials.

The shared account adapter is experimental and read-only; cookies remain in memory.
It does not bypass login challenges or expose attendance member names/reasons.
No account tools are exposed by this MCP server. For vulnerabilities use GitHub's
private vulnerability reporting when available; do not post secrets in public issues.
