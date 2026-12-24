from unittest.mock import AsyncMock

import httpx2
import pytest

from homematicip.connection.connection_context import (
    ConnectionContext,
    ConnectionContextBuilder,
)


@pytest.mark.asyncio
async def test_build_context_with_client_session(mocker):
    response = mocker.Mock(spec=httpx2.Response)
    response.status_code = 200
    response.json.return_value = {"urlREST": "https://example.com/rest", "urlWebSocket": "wss://example.com/ws"}

    lookup_url = "https://example.com/lookup"
    mock_client = AsyncMock(spec=httpx2.AsyncClient)
    mock_client.post.return_value = response

    context = await ConnectionContextBuilder.build_context_async(
        "access_point_id",
        lookup_url,
        httpx_client_session=mock_client
    )

    mock_client.post.assert_called_once()
    assert context.rest_url == "https://example.com/rest"
    assert context.websocket_url == "wss://example.com/ws"
    assert context.accesspoint_id == "access_point_id"

@pytest.mark.asyncio
async def test_build_context_without_client_session(mocker):
    response = mocker.Mock(spec=httpx2.Response)
    response.status_code = 200
    response.json.return_value = {"urlREST": "https://example.com/rest", "urlWebSocket": "wss://example.com/ws"}

    patched = mocker.patch("homematicip.connection.connection_context.httpx2.AsyncClient.post")
    patched.return_value = response

    context = await ConnectionContextBuilder.build_context_async("access_point_id", "https://example.com/lookup")

    patched.assert_called_once()
    assert context.rest_url == "https://example.com/rest"
    assert context.websocket_url == "wss://example.com/ws"
    assert context.accesspoint_id == "access_point_id"


@pytest.mark.asyncio
async def test_build_context_websocket_settings_defaults(mocker):
    response = mocker.Mock(spec=httpx2.Response)
    response.status_code = 200
    response.json.return_value = {
        "urlREST": "https://example.com/rest",
        "urlWebSocket": "wss://example.com/ws",
    }

    patched = mocker.patch("homematicip.connection.connection_context.httpx2.AsyncClient.post")
    patched.return_value = response

    context = await ConnectionContextBuilder.build_context_async(
        "access_point_id",
        "https://example.com/lookup",
    )

    assert context.websocket_heartbeat_interval == 30
    assert context.websocket_connect_timeout == 30
    assert context.websocket_message_stale_timeout == 1800
    assert context.websocket_initial_backoff == 8
    assert context.websocket_max_backoff == 900


@pytest.mark.asyncio
async def test_build_context_carries_websocket_settings(mocker):
    response = mocker.Mock(spec=httpx2.Response)
    response.status_code = 200
    response.json.return_value = {
        "urlREST": "https://example.com/rest",
        "urlWebSocket": "wss://example.com/ws",
    }

    patched = mocker.patch("homematicip.connection.connection_context.httpx2.AsyncClient.post")
    patched.return_value = response

    context = await ConnectionContextBuilder.build_context_async(
        "access_point_id",
        "https://example.com/lookup",
        websocket_heartbeat_interval=15,
        websocket_connect_timeout=12,
        websocket_message_stale_timeout=90,
        websocket_initial_backoff=3,
        websocket_max_backoff=111,
    )

    assert context.websocket_heartbeat_interval == 15
    assert context.websocket_connect_timeout == 12
    assert context.websocket_message_stale_timeout == 90
    assert context.websocket_initial_backoff == 3
    assert context.websocket_max_backoff == 111


@pytest.mark.asyncio
async def test_relookup_uses_the_client_and_url_of_the_first_lookup(mocker):
    response = mocker.Mock(spec=httpx2.Response)
    response.json.side_effect = [
        {"urlREST": "https://old.invalid", "urlWebSocket": "wss://old.invalid"},
        {"urlREST": "https://new.invalid", "urlWebSocket": "wss://new.invalid"},
    ]
    own_client = mocker.patch("homematicip.connection.connection_context.httpx2.AsyncClient.post")
    client = mocker.Mock(post=AsyncMock(return_value=response))
    lookup_url = "https://example.com/lookup"
    context = await ConnectionContextBuilder.build_context_async(
        "access_point_id", lookup_url, httpx_client_session=client
    )

    assert await context.relookup_urls_async() is True

    assert context.rest_url == "https://new.invalid"
    assert context.websocket_url == "wss://new.invalid"
    assert [call.args[0] for call in client.post.await_args_list] == [lookup_url] * 2
    own_client.assert_not_called()


@pytest.mark.asyncio
async def test_relookup_without_client_and_url(mocker):
    response = mocker.Mock(spec=httpx2.Response)
    response.json.return_value = {
        "urlREST": "https://example.com/rest",
        "urlWebSocket": "wss://example.com/ws",
    }
    patched = mocker.patch("homematicip.connection.connection_context.httpx2.AsyncClient.post")
    patched.return_value = response
    context = ConnectionContext(accesspoint_id="access_point_id")

    assert await context.relookup_urls_async() is True

    assert patched.call_args.args[0] == "https://lookup.homematic.com:48335/getHost"
    assert context.rest_url == "https://example.com/rest"
