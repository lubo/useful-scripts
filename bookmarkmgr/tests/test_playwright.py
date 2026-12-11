import re
from typing import TYPE_CHECKING

from playwright.async_api import async_playwright
import pytest
import pytest_asyncio

from bookmarkmgr.playwright import BrowserManager, RequestError, Session

if TYPE_CHECKING:
    from collections.abc import AsyncIterator


@pytest_asyncio.fixture(
    scope="module",
)
async def client_session() -> AsyncIterator[Session]:
    async with (
        async_playwright() as playwright,
        BrowserManager(playwright) as browser_manager,
        Session(browser_manager.get_browser()) as session,
    ):
        yield session


@pytest.mark.asyncio(loop_scope="module")
@pytest.mark.xfail(
    reason=(
        "requires setting HttpsOnlyMode=force_* Chrome policy prior to M154"
    ),
)
async def test_http_is_blocked(client_session: Session) -> None:
    url = "http://portquiz.net/"

    with pytest.raises(
        RequestError,
        match=r"net::ERR_BLOCKED_BY_CLIENT: GET " + re.escape(url),
    ):
        await client_session.get(url)


@pytest.mark.asyncio(loop_scope="module")
async def test_https_is_not_blocked(client_session: Session) -> None:
    url = "https://portquiz.net/"

    with pytest.raises(
        RequestError,
        match=r"net::ERR_SSL_PROTOCOL_ERROR: GET " + re.escape(url),
    ):
        await client_session.get(url)


@pytest.mark.asyncio(loop_scope="module")
async def test_invalid_url(client_session: Session) -> None:
    url = "about:blank"

    with pytest.raises(
        ValueError,
        match=r"Invalid URL: " + re.escape(url),
    ):
        await client_session.get(url)


@pytest.mark.asyncio(loop_scope="module")
async def test_octet_stream_response(client_session: Session) -> None:
    response = await client_session.get("https://httpbin.org/bytes/3")

    actual = dict(  # noqa: C408
        content=response.content,
        content_type=response.headers.get("Content-Type"),
        status_code=response.status_code,
    )
    expected = dict(  # noqa: C408
        content=b"",
        content_type="application/octet-stream",
        status_code=200,
    )

    assert actual == expected


@pytest.mark.asyncio(loop_scope="module")
async def test_redirect_allowed(client_session: Session) -> None:
    response = await client_session.get(
        "https://httpbin.org/redirect/1",
    )

    expected = dict(  # noqa: C408
        status_code=200,
        redirect_url=None,
        url="https://httpbin.org/get",
    )
    actual = dict(  # noqa: C408
        status_code=response.status_code,
        redirect_url=response.redirect_url,
        url=response.url,
    )

    assert actual == expected


@pytest.mark.asyncio(loop_scope="module")
async def test_redirect_disallowed(client_session: Session) -> None:
    response = await client_session.get(
        "https://httpbin.org/redirect/1",
        allow_redirects=False,
    )

    expected = dict(  # noqa: C408
        status_code=302,
        redirect_url="https://httpbin.org/get",
        url="https://httpbin.org/redirect/1",
    )
    actual = dict(  # noqa: C408
        status_code=response.status_code,
        redirect_url=response.redirect_url,
        url=response.url,
    )

    assert actual == expected


@pytest.mark.asyncio(loop_scope="module")
async def test_redirect_url_is_final(client_session: Session) -> None:
    response = await client_session.get(
        "https://httpbin.org/redirect/2",
        allow_redirects=False,
    )

    actual = dict(  # noqa: C408
        redirect_url=response.redirect_url,
        url=response.url,
    )
    expected = dict(  # noqa: C408
        redirect_url="https://httpbin.org/get",
        url="https://httpbin.org/redirect/2",
    )

    assert actual == expected


@pytest.mark.asyncio(loop_scope="module")
async def test_request_error(client_session: Session) -> None:
    url = "https://invalid/"

    with pytest.raises(
        RequestError,
        match=r"net::ERR_NAME_NOT_RESOLVED: GET " + re.escape(url),
    ):
        await client_session.get(url)


@pytest.mark.asyncio(loop_scope="module")
async def test_url_with_fragment_is_not_blocked(
    client_session: Session,
) -> None:
    await client_session.get("https://httpbin.org/status/200#fragment")
