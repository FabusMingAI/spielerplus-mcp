"""MCP serialization of shared SpielerPlus calendar records."""

from spielerplus_client.config_helpers import normalize_subscription as validate_url
from spielerplus_client.events import MAX_ICS_BYTES as MAX_ICS_BYTES
from spielerplus_client.events import parse_calendar, upcoming

__all__ = ["MAX_ICS_BYTES", "validate_url", "parse_events"]


def parse_events(raw, start, end, team, timezone):
    """Keep the established MCP fields, adding shared calendar metadata."""
    return [
        {
            "team": team,
            "uid": event.uid,
            **event.details(),
            "start": event.start.isoformat(),
            "end": event.end.isoformat(),
        }
        for event in upcoming(parse_calendar(raw, start, end, timezone), start)
    ]
