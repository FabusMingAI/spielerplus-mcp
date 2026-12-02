from spielerplus_client.config_helpers import (
    calendar_subscription,
    normalize_subscription,
    subscription_conflict,
    subscription_identity,
)

URL = "https://www.spielerplus.de/events/ics?t=EXAMPLE&u=EXAMPLE"


def test_existing_calendar_identity_is_preserved():
    assert subscription_identity(URL) == URL
    assert subscription_identity(URL, "101") != subscription_identity(URL, "202")


def test_same_feed_membership_conflicts_only_with_same_child():
    entries = [({"url": URL}, {"membership_id": "101"})]
    assert subscription_conflict(entries, URL, "101")
    assert not subscription_conflict(entries, URL, "202")


def test_subscription_discovery_requires_unambiguous_official_url():
    assert calendar_subscription(f'<a href="{URL}">Calendar</a>') == URL
    assert calendar_subscription('<a href="https://evil.example/">Calendar</a>') is None
    assert normalize_subscription(URL.replace("https://", "webcal://")) == URL
