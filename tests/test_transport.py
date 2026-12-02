"""Mock HTTP at the transport boundary; no external calendar requests."""

from datetime import datetime, timedelta
from unittest.mock import patch
from zoneinfo import ZoneInfo

import httpx
import pytest

from spielerplus_mcp import server
from spielerplus_mcp.feeds import parse_events

URL = "https://www.spielerplus.de/events/ics?t=EXAMPLE&u=EXAMPLE"
TZ = ZoneInfo("Europe/Berlin")
START = datetime(2026, 12, 1, tzinfo=TZ)
END = START + timedelta(days=3)
ICS = b"BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nUID:demo\r\nDTSTART:20261202T180000Z\r\nDTEND:20261202T190000Z\r\nSUMMARY:Training\r\nEND:VEVENT\r\nEND:VCALENDAR\r\n"


def load(response):
    real_client = httpx.Client
    requests = []

    def handler(request):
        requests.append(request)
        if isinstance(response, Exception):
            raise response
        return response

    def client(**kwargs):
        assert kwargs["follow_redirects"] is False
        return real_client(transport=httpx.MockTransport(handler), **kwargs)

    with patch.object(server.httpx, "Client", side_effect=client):
        result = server.load_events("Demo", URL, START, END)
    return result, requests


def test_calendar_fetch_preserves_compatibility_and_adds_metadata():
    records, requests = load(httpx.Response(200, content=ICS))
    assert len(requests) == 1
    assert records[0]["team"] == "Demo"
    assert records[0]["start"] == "2026-12-02T19:00:00+01:00"
    assert records[0]["event_type"] == "training"


@pytest.mark.parametrize(
    "response",
    [
        httpx.Response(302, headers={"Location": "https://evil.example/"}),
        httpx.Response(403),
        httpx.Response(200, content=ICS[:-20]),
        httpx.ReadTimeout("private URL must not leak: " + URL),
    ],
)
def test_failures_are_sanitized(response):
    with pytest.raises(ValueError) as error:
        load(response)
    assert str(error.value) == "Unable to load SpielerPlus calendar"
    assert URL not in str(error.value)


def test_download_enforces_cumulative_limit():
    with patch.object(server, "MAX_ICS_BYTES", 10):
        with pytest.raises(ValueError, match="Unable to load"):
            load(httpx.Response(200, content=ICS))


def test_cancelled_event_is_not_returned():
    assert (
        parse_events(
            ICS.replace(b"SUMMARY:Training", b"SUMMARY:Training\r\nSTATUS:CANCELLED"),
            START,
            END,
            "Demo",
            TZ,
        )
        == []
    )


def test_list_events_filters_sorts_and_rejects_unknown_team(monkeypatch):
    monkeypatch.setenv("SPIELERPLUS_CALENDARS", '{"B":"' + URL + '","A":"' + URL + '"}')
    seen = []

    def fetch(name, url, start, end):
        seen.append((name, (end - start).days))
        return [{"team": name, "start": "2026-12-02" if name == "A" else "2026-12-03"}]

    with patch.object(server, "load_events", side_effect=fetch):
        assert [x["team"] for x in server.list_events(999)] == ["A", "B"]
        assert all(days == 365 for _, days in seen)
        seen.clear()
        assert server.list_events(0, "A")[0]["team"] == "A"
        assert seen == [("A", 1)]
        with pytest.raises(ValueError, match="Unknown team"):
            server.list_events(team="missing")


def test_feed_limit_and_malformed_configuration(monkeypatch):
    import json

    monkeypatch.setenv(
        "SPIELERPLUS_CALENDARS", json.dumps({str(i): URL for i in range(31)})
    )
    with pytest.raises(ValueError, match="Too many"):
        server.feeds()
    monkeypatch.setenv("SPIELERPLUS_CALENDARS", "invalid")
    with pytest.raises(ValueError):
        server.feeds()
