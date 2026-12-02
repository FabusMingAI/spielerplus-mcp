"""Shared account transport tests using fictional data and no HA runtime."""

from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from spielerplus_client.account import SpielerPlusAccount
from spielerplus_client.attendance import AccountError

LOGIN = '<form action="/site/login"><input type="hidden" name="_csrf" value="DEMO_CSRF"><input type="email" name="email"><input type="password" name="password"></form>'
TEAMS = '<div class="select-team-item"><a href="/site/switch-user?id=999"></a><div class="select-team-item-meta"><h4>Demo Team</h4></div></div>'


class Content:
    def __init__(self, chunks):
        self.chunks = chunks

    async def iter_chunked(self, size):
        for chunk in self.chunks:
            yield chunk


class Response:
    def __init__(self, status=200, body=b"ok", headers=None):
        self.status = status
        self.headers = headers or {}
        self.content = Content([body[:1], body[1:]])

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass


class Session:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.calls = []

    def request(self, method, url, **kwargs):
        self.calls.append((method, url, kwargs))
        return self.responses.pop(0)

    def get(self, *args, **kwargs):
        return Response(body=kwargs.pop("fixture"))

    async def close(self):
        pass


class AccountTests(IsolatedAsyncioTestCase):
    async def test_login_posts_only_to_validated_official_form(self):
        client = SpielerPlusAccount("demo@example.invalid", "FICTIONAL_PASSWORD", "999")
        client._request = AsyncMock(
            side_effect=[
                (LOGIN, "/site/login"),
                ("", "/site/select-team"),
                (TEAMS, "/site/select-team"),
                ("", "/dashboard/index"),
            ]
        )
        choices = await client.async_login()
        self.assertEqual(choices, {"999": "Demo Team"})
        calls = client._request.call_args_list
        self.assertEqual(
            calls[1].args, ("POST", "https://www.spielerplus.de/site/login")
        )
        self.assertEqual(calls[1].kwargs["data"]["_csrf"], "DEMO_CSRF")
        self.assertEqual(calls[1].kwargs["data"]["password"], "FICTIONAL_PASSWORD")

    async def test_rejected_credentials_are_not_retried_each_poll(self):
        client = SpielerPlusAccount("demo@example.invalid", "FICTIONAL_PASSWORD")
        client._request = AsyncMock(side_effect=AccountError("invalid_auth"))
        for _ in range(2):
            with self.assertRaises(AccountError):
                await client.async_login()
        self.assertEqual(client._request.await_count, 1)

    async def test_existing_private_session_can_recover_without_posting_password(self):
        client = SpielerPlusAccount("demo@example.invalid", "FICTIONAL_PASSWORD")
        client._request = AsyncMock(
            side_effect=[("", "/dashboard/index"), (TEAMS, "/site/select-team")]
        )
        await client.async_login()
        self.assertTrue(all(c.args[0] == "GET" for c in client._request.call_args_list))

    async def test_foreign_redirect_never_receives_credentials(self):
        client = SpielerPlusAccount("demo@example.invalid", "FICTIONAL_PASSWORD")
        session = Session(
            Response(302, headers={"Location": "https://evil.example/capture"})
        )
        client._session = session
        with self.assertRaises(AccountError):
            await client._request(
                "POST", "/site/login", data={"password": "FICTIONAL_PASSWORD"}
            )
        self.assertEqual(len(session.calls), 1)
        self.assertEqual(session.calls[0][1], "https://www.spielerplus.de/site/login")

    async def test_login_redirect_drops_post_body(self):
        client = SpielerPlusAccount("demo@example.invalid", "FICTIONAL_PASSWORD")
        session = Session(
            Response(302, headers={"Location": "/site/select-team"}), Response()
        )
        client._session = session
        await client._request(
            "POST", "/site/login", data={"password": "FICTIONAL_PASSWORD"}
        )
        self.assertEqual(session.calls[1][0], "GET")
        self.assertIsNone(session.calls[1][2]["data"])

    async def test_no_rsvp_write_endpoint_or_method_exists(self):
        client = SpielerPlusAccount("demo@example.invalid", "FICTIONAL_PASSWORD")
        session = Session()
        client._session = session
        for method, path in [
            ("POST", "/events/ajaxsaveparticipation"),
            ("DELETE", "/events/index"),
            ("POST", "/training/update"),
        ]:
            with self.assertRaises(AccountError):
                await client._request(method, path)
        self.assertEqual(session.calls, [])

    async def test_total_html_limit_and_sanitized_failures(self):
        client = SpielerPlusAccount("demo@example.invalid", "FICTIONAL_PASSWORD")
        client._session = Session(Response(body=b"a" * 50))
        with patch("spielerplus_client.account.MAX_HTML_BYTES", 10):
            with self.assertRaises(AccountError) as error:
                await client._request("GET", "/events/index")
        self.assertEqual(str(error.exception), "response_too_large")
        client._session = Session(Response(403))
        with self.assertRaises(AccountError) as error:
            await client._request("GET", "/events/index")
        self.assertEqual(str(error.exception), "access_denied")
