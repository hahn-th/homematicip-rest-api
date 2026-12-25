import json
import logging
from datetime import timedelta
from unittest.mock import AsyncMock, Mock, patch

import httpx2
import pytest
from homematicip_demo.helper import (
    fake_home_download_configuration,
    no_ssl_verification,
)

from conftest import berlin_time
from homematicip.base.channel_event import ChannelEvent
from homematicip.base.code_state_event import CodeStateEvent
from homematicip.base.enums import DeviceType, EventType, FunctionalHomeType, GroupType
from homematicip.client import Client
from homematicip.connection.connection_context import ConnectionContext
from homematicip.connection.throttling import clear_throttled, record_throttled
from homematicip.device import BaseDevice, Device
from homematicip.exceptions.connection_exceptions import (
    HmipAuthenticationError,
    HmipConnectionError,
    HmipThrottlingError,
)
from homematicip.exceptions.home_exceptions import HomeNotInitializedError
from homematicip.functionalHomes import *
from homematicip.group import Group, SecurityZoneGroup
from homematicip.home import Home
from homematicip.rule import *
from homematicip.securityEvent import *


def test_init():
    context = ConnectionContext(auth_token="auth_token", accesspoint_id="access_point_id")
    with patch('homematicip.connection.connection_context.ConnectionContextBuilder.build_context_async',
               return_value=context):
        home = Home()
        home.init('access_point_id', 'auth_token')
        assert home._connection_context is context
        assert home._connection is not None


def test_init_warns_when_lookup_false():
    """lookup=False is deprecated and ignored (the URL lookup always runs).
    Pass a pre-built context via init_with_context to skip the lookup."""
    import warnings

    context = ConnectionContext(auth_token="auth_token", accesspoint_id="access_point_id")
    with patch('homematicip.connection.connection_context.ConnectionContextBuilder.build_context_async',
               return_value=context):
        home = Home()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            home.init('access_point_id', 'auth_token', lookup=False)
        deprecation = [w for w in caught if issubclass(w.category, DeprecationWarning)]
        assert deprecation, "expected DeprecationWarning when lookup=False"
        assert "lookup" in str(deprecation[0].message)


def test_init_with_context(mocker, fake_connection_context_with_ssl):
    httpx_client_session = mocker.Mock(spec=httpx2.AsyncClient)
    home = Home()
    home.init_with_context(fake_connection_context_with_ssl, httpx_client_session=httpx_client_session)
    assert home._connection_context == fake_connection_context_with_ssl
    assert home._connection is not None
    assert home._connection._httpx_client_session is not None


def test_update_event(fake_home: Home):
    fake_handler = Mock()
    fake_home.on_update(fake_handler.method)
    fake_home.fire_update_event()
    fake_handler.method.assert_called()
    fake_home.remove_callback(fake_handler.method)
    assert fake_handler.method not in fake_home._on_update


def test_remove_event(fake_home: Home):
    fake_handler = Mock()
    fake_home.on_remove(fake_handler.method)
    fake_home.fire_remove_event()
    fake_handler.method.assert_called()
    fake_home.remove_callback(fake_handler.method)
    assert fake_handler.method not in fake_home._on_remove


def test_create_event(fake_home: Home):
    fake_handler = Mock()
    fake_home.on_create(fake_handler.method)
    fake_home.fire_create_event()
    fake_handler.method.assert_called()
    fake_home.remove_callback(fake_handler.method)
    assert fake_handler.method not in fake_home._on_create


def test_home_base(fake_home: Home):
    assert fake_home.connected is True
    assert fake_home.currentAPVersion == "1.2.4"
    assert (
            fake_home.deviceUpdateStrategy == DeviceUpdateStrategy.AUTOMATICALLY_IF_POSSIBLE
    )
    assert fake_home.dutyCycle == 8.0
    assert fake_home.pinAssigned is False
    assert fake_home.userRightsManagementActive is True
    assert fake_home.powerMeterCurrency == "EUR"
    assert fake_home.powerMeterUnitPrice == 0.0
    assert fake_home.timeZoneId == "Europe/Vienna"
    assert fake_home.updateState == HomeUpdateState.UP_TO_DATE
    assert fake_home.apExchangeState == ApExchangeState.NONE

    assert fake_home._rawJSONData == fake_home_download_configuration()["home"]


def test_home_str(fake_home: Home):
    assert str(fake_home) == (
        "HOME 00000000-0000-0000-0000-000000000001 connected(True) dutyCycle(8.0)"
        " carrierSense(None) updateState(UP_TO_DATE) currentAPVersion(1.2.4)"
        " availableAPVersion(None) pinAssigned(False) timeZoneId(Europe/Vienna)"
        " securityZoneActivationMode(ACTIVATION_WITH_DEVICE_IGNORELIST)"
        " alarmActive(False) activationInProgress(False)"
        " intrusionAlertThroughSmokeDetectors(False)"
        " weather(temperature(16.6) weatherCondition(LIGHT_CLOUDY)"
        " weatherDayTime(NIGHT) minTemperature(16.6) maxTemperature(16.6)"
        " humidity(54) vaporAmount(5.465858858389302) windSpeed(8.568)"
        " windDirection(294))"
    )


def test_home_location(fake_home: Home):
    assert fake_home.location.city == "1010  Wien, Österreich"
    assert fake_home.location.latitude == "48.208088"
    assert fake_home.location.longitude == "16.358608"
    assert (
            fake_home.location._rawJSONData
            == fake_home_download_configuration()["home"]["location"]
    )
    assert (
            str(fake_home.location)
            == "city(1010  Wien, Österreich) latitude(48.208088) longitude(16.358608)"
    )


def test_home_download_configuration(fake_home: Home):
    configuration = fake_home.download_configuration()

    assert isinstance(configuration, dict)


@pytest.mark.asyncio
async def test_home_download_configuration_without_context():
    home = Home()

    assert home._connection_context is None
    with pytest.raises(HomeNotInitializedError):
        await home.download_configuration_async()


@pytest.mark.asyncio
async def test_home_download_configuration_result_failed(fake_home: Home):
    mock_response = AsyncMock()
    mock_response.success = False
    mock_response.status = 500
    mock_response.status_text = "Internal Server Error"

    with patch.object(fake_home, '_rest_call_async', return_value=mock_response), \
         pytest.raises(HmipConnectionError):
        await fake_home.download_configuration_async()


@pytest.mark.asyncio
async def test_home_download_configuration_auth_error(fake_home: Home):
    mock_response = AsyncMock()
    mock_response.success = False
    mock_response.status = 403
    mock_response.status_text = "Forbidden"
    mock_response.text = '{"errorCode":"INVALID_AUTHORIZATION"}'

    with patch.object(fake_home, '_rest_call_async', return_value=mock_response), \
         pytest.raises(HmipAuthenticationError):
        await fake_home.download_configuration_async()


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_succeeds_first_try(fake_home: Home):
    """Returns immediately when get_current_state_async succeeds."""
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(return_value=None)) as mocked, \
         patch("asyncio.sleep", new=AsyncMock()) as sleep_mock:
        await fake_home.get_current_state_async_with_retry()
    assert mocked.await_count == 1
    sleep_mock.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_retries_on_connection_error(fake_home: Home):
    """Retries on HmipConnectionError, then succeeds."""
    side_effects = [HmipConnectionError("boom"), HmipConnectionError("again"), None]
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(side_effect=side_effects)) as mocked, \
         patch.object(fake_home, "_relookup_hosts_async", new=AsyncMock()), \
         patch("asyncio.sleep", new=AsyncMock()) as sleep_mock:
        await fake_home.get_current_state_async_with_retry(initial_delay=1, max_delay=10)
    assert mocked.await_count == 3
    assert sleep_mock.await_count == 2


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_raises_auth_error_immediately(fake_home: Home):
    """HmipAuthenticationError propagates without retry."""
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(side_effect=HmipAuthenticationError("nope"))) as mocked, \
         patch("asyncio.sleep", new=AsyncMock()) as sleep_mock, \
         pytest.raises(HmipAuthenticationError):
        await fake_home.get_current_state_async_with_retry()
    assert mocked.await_count == 1
    sleep_mock.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_raises_home_not_initialized_immediately(fake_home: Home):
    """HomeNotInitializedError signals a programmer error and must not retry."""
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(side_effect=HomeNotInitializedError())) as mocked, \
         patch("asyncio.sleep", new=AsyncMock()) as sleep_mock, \
         pytest.raises(HomeNotInitializedError):
        await fake_home.get_current_state_async_with_retry()
    assert mocked.await_count == 1
    sleep_mock.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_propagates_cancellation(fake_home: Home):
    """asyncio.CancelledError is re-raised, not swallowed."""
    import asyncio
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(side_effect=asyncio.CancelledError())) as mocked, \
         patch("asyncio.sleep", new=AsyncMock()), \
         pytest.raises(asyncio.CancelledError):
        await fake_home.get_current_state_async_with_retry()
    assert mocked.await_count == 1


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_retries_on_unexpected_exception(fake_home: Home):
    """Unforeseen exceptions also trigger retry (covers cases like the
    NoneType error that motivated keeping a catch-all in the recovery loop)."""
    side_effects = [TypeError("NoneType has no attribute"), None]
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(side_effect=side_effects)) as mocked, \
         patch("asyncio.sleep", new=AsyncMock()) as sleep_mock:
        await fake_home.get_current_state_async_with_retry(initial_delay=1)
    assert mocked.await_count == 2
    assert sleep_mock.await_count == 1


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_follows_a_moved_home(fake_home: Home):
    """A moved home answers 503 on its old host, so a failed refresh looks the hosts up again
    and the next attempt and the websocket go to the new one."""
    context = fake_home._connection_context
    context.rest_url = "https://srv5002.example"
    context.websocket_url = "wss://srv5002.example:8888"
    websocket = Mock()
    websocket.reconnect = AsyncMock()
    fake_home._websocket_client = websocket
    urls_seen = []

    async def get_state(clear_config=False):
        urls_seen.append(context.rest_url)
        if context.rest_url == "https://srv5002.example":
            raise HmipConnectionError("503 Service Unavailable")

    with patch.object(fake_home, "get_current_state_async", new=get_state), \
         patch("homematicip.connection.connection_context.ConnectionUrlResolver.lookup_urls_async",
               new=AsyncMock(return_value=("https://srv5001.example", "wss://srv5001.example:8888"))), \
         patch("asyncio.sleep", new=AsyncMock()):
        await fake_home.get_current_state_async_with_retry(initial_delay=1)

    assert urls_seen == ["https://srv5002.example", "https://srv5001.example"]
    assert context.websocket_url == "wss://srv5001.example:8888"
    websocket.reconnect.assert_awaited_once()


@pytest.mark.asyncio
async def test_relookup_hosts_keeps_the_websocket_when_nothing_moved(fake_home: Home):
    context = fake_home._connection_context
    websocket = Mock()
    websocket.reconnect = AsyncMock()
    fake_home._websocket_client = websocket

    with patch("homematicip.connection.connection_context.ConnectionUrlResolver.lookup_urls_async",
               new=AsyncMock(return_value=(context.rest_url, context.websocket_url))):
        await fake_home._relookup_hosts_async()

    websocket.reconnect.assert_not_awaited()


@pytest.mark.asyncio
async def test_relookup_hosts_ignores_a_failed_lookup(fake_home: Home):
    context = fake_home._connection_context
    rest_url = context.rest_url

    with patch("homematicip.connection.connection_context.ConnectionUrlResolver.lookup_urls_async",
               new=AsyncMock(side_effect=HmipConnectionError("lookup down"))):
        await fake_home._relookup_hosts_async()

    assert context.rest_url == rest_url


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_caps_delay(fake_home: Home):
    """Backoff doubles but does not exceed max_delay."""
    side_effects = [HmipConnectionError("e1"), HmipConnectionError("e2"), HmipConnectionError("e3"), None]
    sleep_args = []
    async def fake_sleep(d):
        sleep_args.append(d)
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(side_effect=side_effects)), \
         patch.object(fake_home, "_relookup_hosts_async", new=AsyncMock()), \
         patch("asyncio.sleep", new=fake_sleep):
        await fake_home.get_current_state_async_with_retry(initial_delay=2, max_delay=5)
    # 2, 4, then capped at 5
    assert sleep_args == [2, 4, 5]


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_waits_max_delay_when_throttled(fake_home: Home):
    """A 429 means the cloud blocks the IP for a while, so the retry waits the full max_delay at once."""
    side_effects = [HmipThrottlingError(), HmipConnectionError("e2"), None]
    sleep_args = []
    async def fake_sleep(d):
        sleep_args.append(d)
    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(side_effect=side_effects)), \
         patch.object(fake_home, "_relookup_hosts_async", new=AsyncMock()), \
         patch("asyncio.sleep", new=fake_sleep):
        await fake_home.get_current_state_async_with_retry(initial_delay=2, max_delay=1500)
    assert sleep_args == [1500, 1500]


@pytest.mark.asyncio
async def test_get_current_state_async_with_retry_waits_out_a_throttle_seen_elsewhere(fake_home: Home, caplog):
    """A 429 recorded by another connection delays the first attempt instead of adding to the block."""
    record_throttled()
    sleeps = []

    async def fake_sleep(delay):
        sleeps.append(delay)
        clear_throttled()

    with patch.object(fake_home, "get_current_state_async", new=AsyncMock(return_value=None)) as mocked, \
         patch("asyncio.sleep", new=fake_sleep):
        await fake_home.get_current_state_async_with_retry()
    mocked.assert_awaited_once()
    assert len(sleeps) == 1
    assert 890 < sleeps[0] <= 900
    assert "The cloud throttled this IP, waiting" in caplog.text


@pytest.mark.asyncio
async def test_wait_for_websocket_connection_returns_true_immediately_when_connected(fake_home: Home):
    """Returns True without sleeping when websocket is already connected."""
    with patch.object(fake_home, "websocket_is_connected", return_value=True), \
         patch("asyncio.sleep", new=AsyncMock()) as sleep_mock:
        result = await fake_home.wait_for_websocket_connection_async()
    assert result is True
    sleep_mock.assert_not_awaited()


@pytest.mark.asyncio
async def test_wait_for_websocket_connection_returns_true_when_connection_arrives(fake_home: Home):
    """Polls and returns True when connection arrives mid-wait."""
    states = [False, False, True]
    with patch.object(fake_home, "websocket_is_connected", side_effect=states), \
         patch("asyncio.sleep", new=AsyncMock()) as sleep_mock:
        result = await fake_home.wait_for_websocket_connection_async(
            timeout=10, poll_interval=2, warning_threshold=100
        )
    assert result is True
    # Two sleeps before the True state arrives
    assert sleep_mock.await_count == 2


@pytest.mark.asyncio
async def test_wait_for_websocket_connection_returns_false_on_timeout(fake_home: Home):
    """Returns False after timeout when never connected."""
    with patch.object(fake_home, "websocket_is_connected", return_value=False), \
         patch("asyncio.sleep", new=AsyncMock()):
        result = await fake_home.wait_for_websocket_connection_async(
            timeout=4, poll_interval=2, warning_threshold=100
        )
    assert result is False


@pytest.mark.asyncio
async def test_wait_for_websocket_connection_respects_uneven_timeout(fake_home: Home):
    """Total wait does not exceed timeout when timeout is not a multiple of poll_interval."""
    sleep_args = []
    async def fake_sleep(d):
        sleep_args.append(d)
    with patch.object(fake_home, "websocket_is_connected", return_value=False), \
         patch("asyncio.sleep", new=fake_sleep):
        await fake_home.wait_for_websocket_connection_async(
            timeout=5, poll_interval=2, warning_threshold=100
        )
    # 2 + 2 + 1 = 5, not 6
    assert sleep_args == [2, 2, 1]
    assert sum(sleep_args) == pytest.approx(5.0)


@pytest.mark.asyncio
async def test_wait_for_websocket_connection_no_double_warning_when_threshold_equals_timeout(
    fake_home: Home, caplog
):
    """warning_threshold == timeout: the timeout warning fires, the threshold warning does not."""
    with patch.object(fake_home, "websocket_is_connected", return_value=False), \
         patch("asyncio.sleep", new=AsyncMock()), \
         caplog.at_level("WARNING"):
        await fake_home.wait_for_websocket_connection_async(
            timeout=4, poll_interval=2, warning_threshold=4
        )
    still_waiting = [r for r in caplog.records if "Still waiting" in r.message]
    timeout_logged = [r for r in caplog.records if "did not reconnect" in r.message]
    assert len(still_waiting) == 0
    assert len(timeout_logged) == 1


@pytest.mark.asyncio
async def test_wait_for_websocket_connection_rejects_non_positive_poll_interval(fake_home: Home):
    """poll_interval <= 0 is rejected up-front to avoid a hung coroutine."""
    with patch.object(fake_home, "websocket_is_connected", return_value=False), \
         pytest.raises(ValueError, match="poll_interval must be positive"):
        await fake_home.wait_for_websocket_connection_async(poll_interval=0)
    with patch.object(fake_home, "websocket_is_connected", return_value=False), \
         pytest.raises(ValueError, match="poll_interval must be positive"):
        await fake_home.wait_for_websocket_connection_async(poll_interval=-1)


@pytest.mark.asyncio
async def test_wait_for_websocket_connection_logs_warning_after_threshold(fake_home: Home, caplog):
    """Emits a single warning once warning_threshold has elapsed."""
    with patch.object(fake_home, "websocket_is_connected", return_value=False), \
         patch("asyncio.sleep", new=AsyncMock()), \
         caplog.at_level("WARNING"):
        await fake_home.wait_for_websocket_connection_async(
            timeout=10, poll_interval=2, warning_threshold=4
        )
    still_waiting = [r for r in caplog.records if "Still waiting" in r.message]
    timeout = [r for r in caplog.records if "did not reconnect" in r.message]
    assert len(still_waiting) == 1
    assert len(timeout) == 1


@pytest.mark.asyncio
async def test_refresh_state_after_reconnect_calls_wait_then_retry(fake_home: Home):
    """Composition: waits for websocket, then runs the retry refresh."""
    call_order = []
    async def fake_wait(**_kwargs):
        call_order.append("wait")
        return True
    async def fake_retry(**_kwargs):
        call_order.append("retry")
    with patch.object(fake_home, "wait_for_websocket_connection_async", new=fake_wait), \
         patch.object(fake_home, "get_current_state_async_with_retry", new=fake_retry):
        await fake_home.refresh_state_after_reconnect_async()
    assert call_order == ["wait", "retry"]


@pytest.mark.asyncio
async def test_refresh_state_after_reconnect_proceeds_on_websocket_timeout(fake_home: Home):
    """Even when wait returns False (timeout), retry still runs."""
    retry_called = []
    async def fake_wait(**_kwargs):
        return False
    async def fake_retry(**_kwargs):
        retry_called.append(True)
    with patch.object(fake_home, "wait_for_websocket_connection_async", new=fake_wait), \
         patch.object(fake_home, "get_current_state_async_with_retry", new=fake_retry):
        await fake_home.refresh_state_after_reconnect_async()
    assert retry_called == [True]


def test_home_update_home(fake_home: Home):
    configuration = fake_home.download_configuration()

    fake_home.update_home(configuration)


def test_home_set_location(fake_home: Home):
    with no_ssl_verification():
        fake_home.set_location("Berlin, Germany", "52.530644", "13.383068")
        fake_home.get_current_state()
        assert fake_home.location.city == "Berlin, Germany"
        assert fake_home.location.latitude == "52.530644"
        assert fake_home.location.longitude == "13.383068"
        assert (
                str(fake_home.location)
                == "city(Berlin, Germany) latitude(52.530644) longitude(13.383068)"
        )


def test_home_weather(fake_home: Home):
    assert fake_home.weather.humidity == 54
    assert fake_home.weather.maxTemperature == 16.6
    assert fake_home.weather.minTemperature == 16.6
    assert fake_home.weather.temperature == 16.6
    assert fake_home.weather.weatherCondition == WeatherCondition.LIGHT_CLOUDY
    assert fake_home.weather.weatherDayTime == WeatherDayTime.NIGHT
    assert fake_home.weather.windDirection == 294
    assert fake_home.weather.windSpeed == 8.568
    assert (
            fake_home.weather._rawJSONData
            == fake_home_download_configuration()["home"]["weather"]
    )
    assert (
            str(fake_home.weather)
            == "temperature(16.6) weatherCondition(LIGHT_CLOUDY) weatherDayTime(NIGHT) minTemperature(16.6) maxTemperature(16.6) humidity(54) vaporAmount(5.465858858389302) windSpeed(8.568) windDirection(294)"
    )


def test_clients(fake_home: Home):
    client = fake_home.search_client_by_id("00000000-0000-0000-0000-000000000000")
    assert client.label == "TEST-Client"
    assert client.homeId == "00000000-0000-0000-0000-000000000001"
    assert client.id == "00000000-0000-0000-0000-000000000000"
    assert client.clientType == ClientType.APP
    assert client.userRole == UserRole.ADMIN
    assert (
        fake_home.search_client_by_id("AA000000-0000-0000-0000-000000000000").userRole
        == UserRole.RESTRICTED_USER
    )
    plugin = Client(None)
    plugin.from_json(
        {"id": "plugin", "label": "Hue", "homeId": client.homeId, "clientType": "PLUGIN"}
    )
    assert plugin.userRole is None

    assert (
            client._rawJSONData
            == fake_home_download_configuration()["clients"][
                "00000000-0000-0000-0000-000000000000"
            ]
    )
    assert str(client) == "label(TEST-Client)"


def test_prada_rule_loads_without_warning(fake_home: Home, caplog):
    js = {
        "id": "00000000-0000-0000-0000-000000000770",
        "homeId": "00000000-0000-0000-0000-000000000001",
        "label": "Zutrittssteuerung - Nach Hause kommen",
        "active": True,
        "ruleErrorCategories": [],
        "type": "PRADA",
    }
    with caplog.at_level(logging.WARNING):
        rule = fake_home._parse_rule(js)
    assert type(rule) is Rule
    assert rule.ruleType == "PRADA"
    assert caplog.records == []


def test_rules(fake_home: Home):
    with no_ssl_verification():
        rule = fake_home.search_rule_by_id("00000000-0000-0000-0000-000000000065")
        assert rule.active is True
        assert rule.label == "Alarmanlage"
        assert isinstance(rule, SimpleRule)
        assert rule.ruleErrorCategories == []
        assert rule.errorRuleTriggerItems == []
        assert rule.errorRuleConditionItems == []
        assert rule.errorRuleActionItems == []

        assert str(rule) == "SIMPLE Alarmanlage active(True)"

        # disable test
        rule.disable()
        rule.set_label("DISABLED_RULE")
        fake_home.get_current_state()
        rule = fake_home.search_rule_by_id("00000000-0000-0000-0000-000000000065")
        assert rule.active is False
        assert rule.label == "DISABLED_RULE"

        # enable test
        rule.enable()
        rule.set_label("ENABLED_RULE")
        fake_home.get_current_state()
        rule = fake_home.search_rule_by_id("00000000-0000-0000-0000-000000000065")
        assert rule.active is True
        assert rule.label == "ENABLED_RULE"

        rule.id = "INVALID_ID"
        result = rule.disable()
        assert not result.success
        result = rule.set_label("NEW LABEL")
        assert not result.success


def test_security_zones_activation(fake_home: Home):
    with no_ssl_verification():
        internal, external = fake_home.get_security_zones_activation()
        assert internal is False
        assert external is False

        fake_home.set_security_zones_activation(True, True)
        fake_home.get_current_state()

        internal, external = fake_home.get_security_zones_activation()
        assert internal is True
        assert external is True


def _make_request_based(fake_home: Home) -> None:
    """relabel the fixture's security zones to the request-based scheme."""
    data = fake_home._fake_cloud.aio_server.data
    data["home"]["functionalHomes"]["SECURITY_AND_ALARM"][
        "securityZoneActivationMode"
    ] = "ACTIVATION_REQUEST_BASED"
    relabel = {"INTERNAL": "ABSENCE", "EXTERNAL": "PRESENCE"}
    for g in data["groups"].values():
        if g["type"] == "SECURITY_ZONE" and g["label"] in relabel:
            g["label"] = relabel[g["label"]]


def _zone_states(fake_home: Home) -> dict:
    return {
        g.label: g.active
        for g in fake_home.groups
        if isinstance(g, SecurityZoneGroup)
    }


def _close_all_windows(fake_home: Home) -> None:
    """the fixture ships three open windows, which would block activation."""
    for device in fake_home._fake_cloud.aio_server.data["devices"].values():
        for channel in (device.get("functionalChannels") or {}).values():
            if channel.get("windowState") is not None:
                channel["windowState"] = "CLOSED"


def test_security_zones_activation_request_based(fake_home: Home):
    with no_ssl_verification():
        _make_request_based(fake_home)
        _close_all_windows(fake_home)
        fake_home.get_current_state()

        assert (
            fake_home.get_functionalHome(SecurityAndAlarmHome).securityZoneActivationMode
            == SecurityZoneActivationMode.ACTIVATION_REQUEST_BASED
        )

        # disarmed
        assert fake_home.get_security_zones_activation() == (False, False)

        # arm home -> only PRESENCE active, reported as (internal, external) = (F, T)
        fake_home.set_security_zones_activation(False, True)
        fake_home.get_current_state()
        assert fake_home.get_security_zones_activation() == (False, True)
        assert _zone_states(fake_home) == {"PRESENCE": True, "ABSENCE": False}

        # arm away -> only ABSENCE active, reported as (T, T)
        fake_home.set_security_zones_activation(True, True)
        fake_home.get_current_state()
        assert fake_home.get_security_zones_activation() == (True, True)
        assert _zone_states(fake_home) == {"PRESENCE": False, "ABSENCE": True}

        # disarm -> neither active
        fake_home.set_security_zones_activation(False, False)
        fake_home.get_current_state()
        assert fake_home.get_security_zones_activation() == (False, False)
        assert _zone_states(fake_home) == {"PRESENCE": False, "ABSENCE": False}


def test_security_zones_activation_request_based_blocked(fake_home: Home):
    """an open window must not silently look like a successful activation."""
    with no_ssl_verification():
        _make_request_based(fake_home)
        fake_home.get_current_state()

        # PRESENCE holds the fixture's three open windows
        result = fake_home.set_security_zones_activation(False, True)

        assert result.status == 200
        assert result.success is False

        problems = fake_home.get_security_zone_activation_problems(result)
        assert problems == {
            "Wohnzimmer": ["WINDOW_NOT_CLOSED"],
            "Balkontüre": ["WINDOW_NOT_CLOSED"],
            "Fenster": ["WINDOW_NOT_CLOSED"],
        }

        # and nothing was armed
        fake_home.get_current_state()
        assert fake_home.get_security_zones_activation() == (False, False)
        assert _zone_states(fake_home) == {"PRESENCE": False, "ABSENCE": False}


def test_security_zones_activation_request_based_unblocked_zone(fake_home: Home):
    """only the zone owning the open windows is blocked."""
    with no_ssl_verification():
        _make_request_based(fake_home)
        fake_home.get_current_state()

        # ABSENCE has no open window, so arming away still works
        result = fake_home.set_security_zones_activation(True, True)

        assert result.success is True
        assert fake_home.get_security_zone_activation_problems(result) == {}

        fake_home.get_current_state()
        assert _zone_states(fake_home) == {"PRESENCE": False, "ABSENCE": True}


def test_security_zone_activation_problem_channels(fake_home: Home):
    """the blocking channels come back in the shape the ignore list expects."""
    with no_ssl_verification():
        _make_request_based(fake_home)
        fake_home.get_current_state()

        result = fake_home.set_security_zones_activation(False, True)

        channels = fake_home.get_security_zone_activation_problem_channels(result)
        assert sorted(channels, key=lambda c: c["deviceId"]) == [
            {"deviceId": "3014F7110000000000000000", "channelIndex": 1},
            {"deviceId": "3014F7110000000000000004", "channelIndex": 1},
            {"deviceId": "3014F7110000000000000005", "channelIndex": 1},
        ]


def test_security_zones_activation_with_ignore_list(fake_home: Home):
    """arm anyway despite the open windows."""
    with no_ssl_verification():
        _make_request_based(fake_home)
        fake_home.get_current_state()

        blocked = fake_home.set_security_zones_activation(False, True)
        assert blocked.success is False

        result = fake_home.set_security_zones_activation_with_ignore_list(
            False,
            True,
            ignorable_device_channels=(
                fake_home.get_security_zone_activation_problem_channels(blocked)
            ),
        )

        assert result.success is True
        assert fake_home.get_security_zone_activation_problems(result) == {}

        fake_home.get_current_state()
        assert fake_home.get_security_zones_activation() == (False, True)
        assert _zone_states(fake_home) == {"PRESENCE": True, "ABSENCE": False}


def test_security_zones_activation_low_battery_warns_but_arms(fake_home: Home, caplog):
    """a low battery must not block arming, but it must be visible in the log."""
    with no_ssl_verification():
        _make_request_based(fake_home)
        _close_all_windows(fake_home)
        # Vorzimmer sits in ABSENCE (the relabelled INTERNAL zone)
        fake_home._fake_cloud.aio_server.data["devices"][
            "3014F7110000000000000007"
        ]["functionalChannels"]["0"]["lowBat"] = True
        fake_home.get_current_state()

        with caplog.at_level(logging.WARNING):
            result = fake_home.set_security_zones_activation(True, True)

        assert result.success is True
        assert "low battery" in caplog.text
        assert "Vorzimmer" in caplog.text

        fake_home.get_current_state()
        assert _zone_states(fake_home) == {"PRESENCE": False, "ABSENCE": True}
        assert [
            d.label for d in fake_home.get_security_zone_low_battery_devices()
        ] == ["Vorzimmer"]


def test_security_zone_ignorable_devices(fake_home: Home):
    """ignorableDeviceChannels reports sensor channels, not channel 0."""
    with no_ssl_verification():
        for g in fake_home._fake_cloud.aio_server.data["groups"].values():
            if g["type"] == "SECURITY_ZONE" and g["label"] == "EXTERNAL":
                g["ignorableDeviceChannels"] = [
                    {"deviceId": "3014F7110000000000000005", "channelIndex": 1},
                    {"deviceId": "3014F7110000000000000000", "channelIndex": 1},
                    # same device again, must not be listed twice
                    {"deviceId": "3014F7110000000000000000", "channelIndex": 0},
                ]
        fake_home.get_current_state()

        zone = next(
            g
            for g in fake_home.groups
            if isinstance(g, SecurityZoneGroup) and g.label == "EXTERNAL"
        )
        assert [d.label for d in zone.ignorableDevices] == ["Wohnzimmer", "Balkontüre"]


def test_security_zone_omitted_active_key(fake_home: Home):
    with no_ssl_verification():
        _make_request_based(fake_home)
        # a disarmed request-based zone omits "active" entirely
        for g in fake_home._fake_cloud.aio_server.data["groups"].values():
            if g["type"] == "SECURITY_ZONE":
                g.pop("active", None)
        fake_home.get_current_state()

        assert fake_home.get_security_zones_activation() == (False, False)
        assert all(z is False for z in _zone_states(fake_home).values())


def test_set_pin(fake_home: Home):
    with no_ssl_verification():
        def get_pin(fake_home_inner):
            result = fake_home_inner._rest_call("home/getPin")
            return result.json["pin"]

        assert get_pin(fake_home) is None

        fake_home.set_pin("1234")
        assert get_pin(fake_home) == "1234"

        fake_home.set_pin("5555")

        # ignore errors. just check if the old pin is still active
        assert get_pin(fake_home) == "1234"

        fake_home.set_pin("5555", "1234")
        assert get_pin(fake_home) == "5555"

        # The PIN sent for one-shot authentication must not leak into the
        # connection's persistent headers (regression: it used to).
        assert "PIN" not in fake_home._connection._headers

        fake_home.set_pin(None, "5555")
        assert get_pin(fake_home) is None
        assert "PIN" not in fake_home._connection._headers


def test_set_timezone(fake_home: Home):
    with no_ssl_verification():
        assert fake_home.timeZoneId == "Europe/Vienna"
        fake_home.set_timezone("Europe/Berlin")
        fake_home.get_current_state()
        assert fake_home.timeZoneId == "Europe/Berlin"

        fake_home.set_timezone("Europe/Vienna")
        fake_home.get_current_state()
        assert fake_home.timeZoneId == "Europe/Vienna"


def test_set_powermeter_unit_price(fake_home: Home):
    with no_ssl_verification():
        fake_home.set_powermeter_unit_price(12.0)
        fake_home.get_current_state()
        assert fake_home.powerMeterUnitPrice == 12.0
        fake_home.set_powermeter_unit_price(8.5)
        fake_home.get_current_state()
        assert fake_home.powerMeterUnitPrice == 8.5


def test_indoor_climate_home(fake_home: Home):
    with no_ssl_verification():
        for fh in fake_home.functionalHomes:
            if not isinstance(fh, IndoorClimateHome):
                continue
            assert fh.active is True
            assert fh.absenceType == AbsenceType.NOT_ABSENT
            assert fh.coolingEnabled is False
            assert fh.ecoDuration == EcoDuration.PERMANENT
            assert fh.ecoTemperature == 17.0
            assert fh.optimumStartStopEnabled is False

            minutes = 20
            fake_home.activate_absence_with_duration(minutes)
            absence_end = datetime.now() + timedelta(minutes=minutes)
            absence_end = absence_end.replace(second=0, microsecond=0)

            fake_home.get_current_state()

            assert fh.absenceType == AbsenceType.PERIOD
            assert fh.absenceEndTime == absence_end

            absence_end = datetime.strptime("2100_01_01 22:22", "%Y_%m_%d %H:%M")

            fake_home.activate_absence_with_period(absence_end)

            fake_home.get_current_state()

            assert fh.absenceType == AbsenceType.PERIOD
            assert fh.absenceEndTime == absence_end

            fake_home.activate_absence_permanent()

            fake_home.get_current_state()

            assert fh.absenceType == AbsenceType.PERMANENT
            assert fh.absenceEndTime == datetime.strptime(
                "2100_12_31 23:59", "%Y_%m_%d %H:%M"
            )
            assert fh.ecoDuration == EcoDuration.PERMANENT

            fake_home.deactivate_absence()

            fake_home.get_current_state()
            assert fh.absenceType == AbsenceType.NOT_ABSENT
            assert fh.absenceEndTime is None


def test_get_functionalHome(fake_home: Home):
    functional_home = fake_home.get_functionalHome(SecurityAndAlarmHome)
    assert isinstance(functional_home, SecurityAndAlarmHome)

    functional_home = fake_home.get_functionalHome(IndoorClimateHome)
    assert isinstance(functional_home, IndoorClimateHome)

    functional_home = fake_home.get_functionalHome(WeatherAndEnvironmentHome)
    assert isinstance(functional_home, WeatherAndEnvironmentHome)

    functional_home = fake_home.get_functionalHome(AccessControlHome)
    assert isinstance(functional_home, AccessControlHome)

    functional_home = fake_home.get_functionalHome(Home)
    assert functional_home is None


def test_security_setIntrusionAlertThroughSmokeDetectors(fake_home: Home):
    with no_ssl_verification():
        security_alarm_home = fake_home.get_functionalHome(SecurityAndAlarmHome)
        assert security_alarm_home.intrusionAlertThroughSmokeDetectors is False

        fake_home.set_intrusion_alert_through_smoke_detectors(True)
        fake_home.get_current_state()
        security_alarm_home = fake_home.get_functionalHome(SecurityAndAlarmHome)
        assert security_alarm_home.intrusionAlertThroughSmokeDetectors is True

        fake_home.set_intrusion_alert_through_smoke_detectors(False)
        fake_home.get_current_state()
        security_alarm_home = fake_home.get_functionalHome(SecurityAndAlarmHome)
        assert security_alarm_home.intrusionAlertThroughSmokeDetectors is False


def test_heating_vacation(fake_home: Home):
    with no_ssl_verification():
        tomorrow = datetime.now() + timedelta(days=1)
        tomorrow = tomorrow.replace(second=0, microsecond=0)

        fake_home.activate_vacation(tomorrow, 12)

        fake_home.get_current_state()
        heating_home = fake_home.get_functionalHome(IndoorClimateHome)
        assert heating_home.absenceEndTime == tomorrow
        assert heating_home.absenceType == AbsenceType.VACATION

        fake_home.deactivate_vacation()

        fake_home.get_current_state()
        heating_home = fake_home.get_functionalHome(IndoorClimateHome)
        assert heating_home.absenceEndTime is None
        assert heating_home.absenceType == AbsenceType.NOT_ABSENT


def test_security_setZoneActivationDelay(fake_home: Home):
    with no_ssl_verification():
        security_alarm_home = fake_home.get_functionalHome(SecurityAndAlarmHome)
        assert security_alarm_home.zoneActivationDelay == 0.0

        fake_home.set_zone_activation_delay(5.0)
        fake_home.get_current_state()
        security_alarm_home = fake_home.get_functionalHome(SecurityAndAlarmHome)
        assert security_alarm_home.zoneActivationDelay == 5.0

        fake_home.set_zone_activation_delay(0.0)
        fake_home.get_current_state()
        security_alarm_home = fake_home.get_functionalHome(SecurityAndAlarmHome)
        assert security_alarm_home.zoneActivationDelay == 0.0


def test_home_getSecurityJournal(fake_home: Home):
    with no_ssl_verification():
        journal = fake_home.get_security_journal()
        # todo make more advanced tests
        assert isinstance(journal[0], ActivationChangedEvent)
        assert isinstance(journal[1], ActivationChangedEvent)
        assert isinstance(journal[2], AccessPointDisconnectedEvent)
        assert isinstance(journal[3], AccessPointConnectedEvent)
        assert isinstance(journal[4], SensorEvent)
        assert isinstance(journal[5], SabotageEvent)
        assert isinstance(journal[6], MoistureDetectionEvent)
        assert isinstance(journal[7], SecurityEvent)
        assert type(journal[8]) is SecurityEvent
        assert journal[8].eventType == "MOTION_EVENT"


def test_home_unknown_types(fake_home: Home):
    with no_ssl_verification():
        fake_home._rest_call("fake/loadConfig", {"file": "unknown_types.json"})
        fake_home.get_current_state(clear_config=True)
        group = fake_home.groups[0]
        assert isinstance(group, Group)
        assert group.groupType == "DUMMY_GROUP"

        device = fake_home.devices[0]
        assert isinstance(device, BaseDevice)
        assert device.deviceType == "DUMMY_DEVICE"

        func_home = fake_home.functionalHomes[0]
        assert isinstance(func_home, FunctionalHome)
        assert func_home.solution == "DUMMY_FUNCTIONAL_HOME"


def test_home_unknown_functional_home_not_duplicated_on_reload(fake_home: Home):
    """Repeated state updates must not append duplicate FunctionalHome entries
    for unknown solution types (regression: previously the unknown-type fallback
    path always appended without deduping by solution)."""
    with no_ssl_verification():
        fake_home._rest_call("fake/loadConfig", {"file": "unknown_types.json"})
        fake_home.get_current_state(clear_config=True)
        before = len(fake_home.functionalHomes)
        assert before >= 1

        # Second update without clear_config (functionalHomes is not cleared
        # by clear_config, so this is the relevant code path).
        fake_home.get_current_state()
        assert len(fake_home.functionalHomes) == before


def test_home_getOAuthOTK(fake_home: Home):
    with no_ssl_verification():
        token = fake_home.get_OAuth_OTK()
        assert token.authToken == "C001ED"
        assert token.expirationTimestamp == berlin_time(2018, 12, 23, 13, 38, 21, 680000)


def test_search_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F71100000000000WWRC6", 10)
        assert ch.index == 10
        assert ch.device.id == "3014F71100000000000WWRC6"


def test_get_devices_fails(fake_home: Home):
    config = fake_home.download_configuration()

    with patch.object(fake_home, 'search_device_by_id', side_effect=Exception("Device not found")):
        result = fake_home._get_devices(config)
        assert result is None


def test_get_devices_skips_a_failing_device(fake_home: Home):
    config = fake_home.download_configuration()
    failing_id = next(iter(config["devices"]))
    search_device_by_id = fake_home.search_device_by_id

    def search(id_):
        if id_ == failing_id:
            raise Exception("broken device")
        return search_device_by_id(id_)

    fake_home.devices = []
    with patch.object(fake_home, "search_device_by_id", side_effect=search):
        fake_home._get_devices(config)

    assert len(fake_home.devices) == len(config["devices"]) - 1
    assert fake_home.search_device_by_id(failing_id) is None


def test_devices_load_without_status_and_rssi_fields(fake_home: Home):
    config = fake_home.download_configuration()
    device_id = "3014F7110000000000000108"
    raw = config["devices"][device_id]
    del raw["lastStatusUpdate"]
    del raw["functionalChannels"]["0"]["rssiDeviceValue"]
    del raw["functionalChannels"]["0"]["rssiPeerValue"]

    fake_home.devices = []
    fake_home._get_devices(config)
    fake_home._load_functionalChannels()

    device = fake_home.search_device_by_id(device_id)
    assert device.lastStatusUpdate is None
    channel = device.functionalChannels[0]
    assert channel.rssiDeviceValue is None
    assert channel.rssiPeerValue is None
    assert channel.dutyCycle is False


def test_refresh_continues_after_a_failing_channel(fake_home: Home, caplog):
    config = fake_home.download_configuration()
    failing, *_, last = fake_home.devices
    del config["devices"][failing.id]["functionalChannels"]["0"]["label"]
    config["devices"][last.id]["functionalChannels"]["0"]["label"] = "refreshed"

    fake_home._get_devices(config)
    fake_home._load_functionalChannels()

    assert last.functionalChannels[0].label == "refreshed"
    assert "Error while parsing functionalChannel" in caplog.text
    assert failing.id not in caplog.text


@pytest.mark.parametrize("clear_config", [True, False])
def test_refresh_continues_after_a_failing_client(
    fake_home: Home, caplog, clear_config: bool
):
    config = fake_home.download_configuration()
    failing_id = next(iter(config["clients"]))
    del config["clients"][failing_id]["label"]
    group_id = next(iter(config["groups"]))
    config["groups"][group_id]["label"] = "refreshed"

    fake_home.update_home(config, clear_config)

    # a known client stays, a new one is left out
    known = set() if clear_config else {failing_id}
    assert {c.id for c in fake_home.clients} == (
        config["clients"].keys() - {failing_id} | known
    )
    assert len(fake_home.devices) == len(config["devices"])
    assert len(fake_home.groups) == len(config["groups"])
    assert fake_home.search_group_by_id(group_id).label == "refreshed"
    assert f"Could not load client {failing_id}" in caplog.text


class _BrokenParser:
    def __init__(self, *args):
        pass

    def from_json(self, *args):
        raise KeyError("broken")


def test_parse_device_does_not_hide_an_error_as_an_unknown_type(fake_home: Home):
    raw = next(
        d
        for d in fake_home.download_configuration()["devices"].values()
        if d["type"] == "SMOKE_DETECTOR"
    )
    fake_home._typeClassMap = {
        **fake_home._typeClassMap,
        DeviceType.SMOKE_DETECTOR: _BrokenParser,
    }

    with pytest.raises(KeyError):
        fake_home._parse_device(raw)


@pytest.mark.parametrize(
    ("device_type", "warns"),
    [("BRAND_SWITCH_MEASURING_INTERNATIONAL", False), ("NOT_A_DEVICE_TYPE", True)],
)
def test_parse_device_warns_only_for_an_unknown_type(
    fake_home: Home, caplog, device_type: str, warns: bool
):
    raw = {
        **fake_home.download_configuration()["devices"]["3014F7110000000000000108"],
        "type": device_type,
    }

    with caplog.at_level(logging.WARNING, logger="homematicip.async_home"):
        device = fake_home._parse_device(raw)

    assert type(device) is fake_home._typeClassMap[DeviceType.BASE_DEVICE]
    assert ("There is no class for device" in caplog.text) is warns


@pytest.mark.parametrize(
    ("group_type", "warns"),
    [("WATERING_PROFILE", False), ("NOT_A_GROUP_TYPE", True)],
)
def test_parse_group_warns_only_for_an_unknown_type(
    fake_home: Home, caplog, group_type: str, warns: bool
):
    raw = {
        **fake_home.download_configuration()["groups"][
            "00000000-0000-0000-0000-0000000000WP"
        ],
        "type": group_type,
    }
    fake_home._typeGroupMap = {
        k: v for k, v in fake_home._typeGroupMap.items() if k != GroupType.WATERING_PROFILE
    }

    with caplog.at_level(logging.WARNING, logger="homematicip.async_home"):
        fake_home._parse_group(raw)

    assert ("There is no class for group" in caplog.text) is warns


def test_get_groups_skips_a_failing_group(fake_home: Home):
    config = fake_home.download_configuration()
    fake_home._typeGroupMap = {
        **fake_home._typeGroupMap,
        GroupType.SECURITY_ZONE: _BrokenParser,
    }

    fake_home.groups = []
    fake_home._get_groups(config)

    loaded = {g.id for g in fake_home.groups}
    for id_, raw in config["groups"].items():
        assert (id_ in loaded) == (raw["type"] != "SECURITY_ZONE")


def test_get_functional_homes_skips_a_failing_home(fake_home: Home):
    config = fake_home.download_configuration()
    fake_home._typeFunctionalHomeMap = {
        **fake_home._typeFunctionalHomeMap,
        FunctionalHomeType.ENERGY: _BrokenParser,
    }

    fake_home.functionalHomes = []
    fake_home._get_functionalHomes(config["home"])

    solutions = {fh.solution for fh in fake_home.functionalHomes}
    assert solutions == set(config["home"]["functionalHomes"]) - {"ENERGY"}


def test_search_channel_not_found(fake_home: Home):
    ch = fake_home.search_channel("3014F71100000000000WWRC6", 100)
    assert ch is None


def test_set_cooling(fake_home):
    result = fake_home.set_cooling(True)
    assert result.success


def test_set_cooling_enabled(fake_home: Home):
    with no_ssl_verification():
        result = fake_home.set_cooling_enabled(True)
        assert result.success
        fake_home.get_current_state()
        fh = next(f for f in fake_home.functionalHomes if isinstance(f, IndoorClimateHome))
        assert fh.coolingEnabled is True


def test_get_security_journal_with_error(fake_home: Home):
    with patch.object(fake_home, '_rest_call_async', return_value=AsyncMock(success=False)):
        result = fake_home.get_security_journal()
        assert result is None


def test_set_zones_device_assignment(fake_home: Home):
    d = Device(None)
    d.id = "device1"
    internal = external = [d]
    with patch.object(fake_home, '_rest_call_async', return_value=AsyncMock(success=True)):
        result = fake_home.set_zones_device_assignment(internal, external)
        assert result.success


@pytest.mark.asyncio
async def test_on_message_group_changed(fake_home):
    # preparing event data for group changed
    group = fake_home.groups[0]
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "GROUP_CHANGED",
                        "group": group._rawJSONData,
                    }
            }
    }
    fake_handler = Mock()
    group.on_update(fake_handler)
    await fake_home._ws_on_message(json.dumps(payload))

    fake_handler.assert_called()


@pytest.mark.asyncio
async def test_on_message_unknown_event_is_logged_without_ids(fake_home, caplog):
    group = fake_home.groups[0]
    fake_handler = Mock()
    group.on_update(fake_handler)
    payload = {
        "events": {
            "0": {
                "pushEventType": "NEW_EVENT",
                "deviceId": "3014F711SECRET",
                "device": {"id": "3014F711SECRET", "newValue": 42},
            },
            "1": {"pushEventType": "GROUP_CHANGED", "group": group._rawJSONData},
        }
    }

    await fake_home._ws_on_message(json.dumps(payload))

    assert "Unknown EventType 'NEW_EVENT'" in caplog.text
    assert "'newValue': 42" in caplog.text
    assert "3014F711SECRET" not in caplog.text
    fake_handler.assert_called_once()


@pytest.mark.asyncio
async def test_on_message_value_error_is_not_an_unknown_event(fake_home, caplog):
    group = fake_home.groups[0]
    payload = {
        "events": {
            "0": {"pushEventType": "GROUP_CHANGED", "group": group._rawJSONData},
        }
    }

    with patch.object(group, "from_json", side_effect=ValueError("bad value")):
        await fake_home._ws_on_message(json.dumps(payload))

    assert "Unknown EventType" not in caplog.text
    assert [r.exc_info[0] for r in caplog.records if r.exc_info] == [ValueError]


@pytest.mark.asyncio
async def test_on_message_group_changed_add(fake_home):
    # preparing event data for group changed
    group = fake_home.groups[0]
    group.id = "0815"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "GROUP_CHANGED",
                        "group": group._rawJSONData,
                    }
            }
    }
    group_before = len(fake_home.groups)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.groups) == group_before + 1


@pytest.mark.asyncio
async def test_on_message_group_added(fake_home):
    # preparing event data for group changed
    group = fake_home.groups[0]
    group.id = "0815"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "GROUP_ADDED",
                        "group": group._rawJSONData,
                    }
            }
    }
    group_before = len(fake_home.groups)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.groups) == group_before + 1


@pytest.mark.asyncio
async def test_on_message_group_removed(fake_home):
    # preparing event data for group changed
    group = fake_home.groups[0]
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "GROUP_REMOVED",
                        "id": group.id,
                    }
            }
    }
    group_before = len(fake_home.groups)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.groups) == group_before - 1


@pytest.mark.asyncio
async def test_on_message_device_changed(fake_home):
    # preparing event data for device changed
    device = fake_home.devices[0]
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_CHANGED",
                        "device": device._rawJSONData,
                    }
            }
    }
    fake_handler = Mock()
    device.on_update(fake_handler)
    await fake_home._ws_on_message(json.dumps(payload))

    fake_handler.assert_called()


@pytest.mark.asyncio
async def test_on_message_device_changed_add(fake_home):
    # preparing event data for device changed
    device = fake_home.devices[0]
    device.id = "0815"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_CHANGED",
                        "device": device._rawJSONData,
                    }
            }
    }
    device_before = len(fake_home.devices)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.devices) == device_before + 1


@pytest.mark.asyncio
async def test_on_message_device_added(fake_home):
    # preparing event data for device changed
    device = fake_home.devices[0]
    device.id = "0815"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_ADDED",
                        "device": device._rawJSONData,
                    }
            }
    }
    device_before = len(fake_home.devices)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.devices) == device_before + 1


@pytest.mark.asyncio
async def test_on_message_device_removed(fake_home):
    # preparing event data for group changed
    device = fake_home.devices[0]
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_REMOVED",
                        "id": device.id,
                    }
            }
    }
    devices_before = len(fake_home.devices)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.devices) == devices_before - 1


@pytest.mark.asyncio
async def test_on_message_client_added(fake_home):
    # preparing event data for group changed
    client = fake_home.clients[0]
    client.id = "0815"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "CLIENT_ADDED",
                        "client": client._rawJSONData,
                    }
            }
    }
    group_before = len(fake_home.clients)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.clients) == group_before + 1


@pytest.mark.asyncio
async def test_on_message_client_changed(fake_home):
    client = fake_home.clients[0]
    raw_data = client._rawJSONData
    raw_data["label"] = "sample"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "CLIENT_CHANGED",
                        "client": raw_data,
                    }
            }
    }
    fake_handler = Mock()
    client.on_update(fake_handler)
    await fake_home._ws_on_message(json.dumps(payload))

    assert fake_handler.called


@pytest.mark.asyncio
async def test_on_message_client_removed(fake_home):
    # preparing event data for group changed
    client = fake_home.clients[0]
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "CLIENT_REMOVED",
                        "id": client.id,
                    }
            }
    }
    fake_handler = Mock()
    client.on_remove(fake_handler)
    clients_before = len(fake_home.clients)
    await fake_home._ws_on_message(json.dumps(payload))

    assert len(fake_home.clients) == clients_before - 1
    assert fake_handler.called


@pytest.mark.asyncio
async def test_on_message_home_changed(fake_home):
    raw_data = fake_home._rawJSONData
    raw_data["label"] = "sample"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "HOME_CHANGED",
                        "home": raw_data,
                    }
            }
    }
    fake_handler = Mock()
    fake_home.on_update(fake_handler)
    await fake_home._ws_on_message(json.dumps(payload))

    assert fake_handler.called


async def test_websocket_channel_event(fake_home: Home):
    # preparing event data for channel event
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_CHANNEL_EVENT",
                        "deviceId": "3014F7110000000000DSDPCB",
                        "channelIndex": 1,
                        "channelEventType": "DOOR_BELL_SENSOR_EVENT",
                        "functionalChannelIndex": 1,
                    }
            }
    }
    fake_handler = Mock()
    channel = fake_home.search_channel("3014F7110000000000DSDPCB", 1)
    channel.add_on_channel_event_handler(fake_handler)
    await fake_home._ws_on_message(json.dumps(payload))

    channel_event = ChannelEvent()
    channel_event.from_json(payload["events"]["0"])
    fake_handler.assert_called_once_with(channel_event)


async def test_websocket_channel_event_uses_functional_channel(fake_home: Home):
    # From a real HmIP-WGS: the second key is channelIndex 2, but its event
    # entity sits on functional channel 5. Channel 2 is the backlight.
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_CHANNEL_EVENT",
                        "deviceId": "3014F7110000000000000WGS",
                        "channelIndex": 2,
                        "channelEventType": "KEY_PRESS_SHORT",
                        "functionalChannelIndex": 5,
                    }
            }
    }
    key_handler = Mock()
    backlight_handler = Mock()
    fake_home.search_channel("3014F7110000000000000WGS", 5).add_on_channel_event_handler(key_handler)
    fake_home.search_channel("3014F7110000000000000WGS", 2).add_on_channel_event_handler(backlight_handler)
    await fake_home._ws_on_message(json.dumps(payload))

    assert key_handler.call_count == 1
    assert key_handler.call_args.args[0].channelEventType == "KEY_PRESS_SHORT"
    backlight_handler.assert_not_called()


async def test_websocket_channel_event_without_functional_channel(fake_home: Home):
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_CHANNEL_EVENT",
                        "deviceId": "3014F7110000000000DSDPCB",
                        "channelIndex": 1,
                        "channelEventType": "DOOR_BELL_SENSOR_EVENT",
                    }
            }
    }
    fake_handler = Mock()
    fake_home.search_channel("3014F7110000000000DSDPCB", 1).add_on_channel_event_handler(fake_handler)
    await fake_home._ws_on_message(json.dumps(payload))

    assert fake_handler.call_count == 1


@pytest.mark.parametrize(
    ("code_index", "code_state"),
    [
        (1, "KNOWN_CODE_ID_RECEIVED"),
        (32, "UNKNOWN_CODE_DETECTED"),
    ],
)
async def test_websocket_device_code_state_event(
    fake_home: Home, caplog, code_index: int, code_state: str
):
    # HmIP-WKP emits this event when a code is entered. Verify it is
    # recognized (no "Unknown EventType" warning), forwarded via onEvent,
    # and dispatched to the device's typed code-state handler with the
    # raw codeState string preserved.
    device_id = "3014F7110000RAIN_SENSOR"
    payload = {
        "events":
            {
                "0":
                    {
                        "pushEventType": "DEVICE_CODE_STATE_EVENT",
                        "deviceId": device_id,
                        "codeIndex": code_index,
                        "codeState": code_state,
                    }
            }
    }
    event_handler = Mock()
    fake_home.onEvent += event_handler
    device_handler = Mock()
    device = fake_home.search_device_by_id(device_id)
    device.add_on_code_state_event_handler(device_handler)
    with caplog.at_level("WARNING", logger="homematicip.async_home"):
        await fake_home._ws_on_message(json.dumps(payload))

    assert "Unknown EventType" not in caplog.text
    event_handler.assert_called_once()
    fired = event_handler.call_args.args[0]
    assert fired[0]["eventType"] == EventType.DEVICE_CODE_STATE_EVENT

    expected = CodeStateEvent(
        pushEventType="DEVICE_CODE_STATE_EVENT",
        deviceId=device_id,
        codeIndex=code_index,
        codeState=code_state,
    )
    device_handler.assert_called_once_with(expected)


@pytest.mark.parametrize("push_event_type", ["CURRENT_STATE", "INCLUSION_REQUESTED"])
async def test_websocket_event_without_handler(fake_home: Home, caplog, push_event_type: str):
    payload = {"events": {"0": {"pushEventType": push_event_type}}}
    event_handler = Mock()
    fake_home.onEvent += event_handler
    with caplog.at_level("WARNING", logger="homematicip.async_home"):
        await fake_home._ws_on_message(json.dumps(payload))

    assert "Unknown EventType" not in caplog.text
    fired = event_handler.call_args.args[0]
    assert fired == [{"eventType": EventType(push_event_type), "data": None}]


@pytest.mark.asyncio
async def test_enable_events():
    fake_home = Home()
    fake_home._connection_context = Mock(spec=ConnectionContext)
    mock_websocket_handler = Mock()
    mock_websocket_handler.start = AsyncMock()
    mock_websocket_handler.is_running.return_value = False
    mock_additional_handler = AsyncMock()

    with patch('homematicip.async_home.WebsocketHandler', return_value=mock_websocket_handler):
        await fake_home.enable_events(mock_additional_handler)

        assert fake_home._websocket_client is mock_websocket_handler
        assert mock_websocket_handler.start.called
        assert len(mock_websocket_handler.add_on_message_handler.mock_calls) == 2


@pytest.mark.asyncio
async def test_enable_events_active():
    fake_home = Home()
    fake_home._websocket_client = Mock()
    fake_home._websocket_client.is_running.return_value = True
    await fake_home.enable_events()

    assert not fake_home._websocket_client.start.called


@pytest.mark.asyncio
async def test_enable_events_reconnects_when_client_exists_but_is_disconnected():
    fake_home = Home()
    fake_home._connection_context = Mock(spec=ConnectionContext)
    stale_websocket_handler = Mock()
    stale_websocket_handler.is_running.return_value = False
    stale_websocket_handler.stop = AsyncMock()
    fake_home._websocket_client = stale_websocket_handler

    new_websocket_handler = Mock()
    new_websocket_handler.start = AsyncMock()
    new_websocket_handler.is_running.return_value = False

    with patch('homematicip.async_home.WebsocketHandler', return_value=new_websocket_handler):
        await fake_home.enable_events()

    stale_websocket_handler.stop.assert_awaited_once()
    assert fake_home._websocket_client is new_websocket_handler
    new_websocket_handler.start.assert_awaited_once()


@pytest.mark.asyncio
async def test_disable_events():
    fake_home = Home()
    fake_client = AsyncMock()
    fake_home._websocket_client = fake_client
    await fake_home.disable_events_async()

    assert fake_home._websocket_client is None
    assert fake_client.stop.called


def test_websocket_is_connected_returns_bool():
    fake_home = Home()
    assert fake_home.websocket_is_connected() is False

    fake_home._websocket_client = Mock()
    fake_home._websocket_client.is_connected.return_value = True

    assert fake_home.websocket_is_connected() is True


def test_websocket_message_metrics_wrappers():
    fake_home = Home()
    assert fake_home.websocket_last_message_time() is None
    assert fake_home.websocket_message_count() == 0
    assert fake_home.websocket_seconds_since_last_message() is None
    assert fake_home.websocket_reconnect_attempt_count() == 0
    assert fake_home.websocket_last_disconnect_reason() is None

    fake_home._websocket_client = Mock()
    fake_home._websocket_client.last_message_time.return_value = 123.0
    fake_home._websocket_client.message_count.return_value = 7
    fake_home._websocket_client.seconds_since_last_message.return_value = 4.5
    fake_home._websocket_client.reconnect_attempt_count.return_value = 2
    fake_home._websocket_client.last_disconnect_reason.return_value = "idle timeout"

    assert fake_home.websocket_last_message_time() == 123.0
    assert fake_home.websocket_message_count() == 7
    assert fake_home.websocket_seconds_since_last_message() == 4.5
    assert fake_home.websocket_reconnect_attempt_count() == 2
    assert fake_home.websocket_last_disconnect_reason() == "idle timeout"
