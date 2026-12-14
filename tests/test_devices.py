from unittest.mock import AsyncMock, Mock, patch

import pytest
from homematicip_demo.helper import (
    fake_home_download_configuration,
    no_ssl_verification,
)

from conftest import berlin_time
from homematicip.base.enums import (
    DeviceType,
    FunctionalChannelType,
    LockState,
    MultiModeInputMode,
)
from homematicip.base.functionalChannels import *
from homematicip.class_maps import TYPE_CLASS_MAP, TYPE_FUNCTIONALCHANNEL_MAP
from homematicip.commands import functional_channel_commands
from homematicip.device import *
from homematicip.home import Home


def _full_flush_lock_controller_json():
    return {
        "availableFirmwareVersion": "0.0.0",
        "connectionType": "HMIP_RF",
        "deviceArchetype": "HMIP",
        "firmwareVersion": "1.0.10",
        "firmwareVersionInteger": 65546,
        "functionalChannels": {
            "0": {
                "configPending": False,
                "deviceId": "3014F7110000000000000026",
                "dutyCycle": False,
                "functionalChannelType": "DEVICE_BASE",
                "groupIndex": 0,
                "groups": [],
                "index": 0,
                "label": "",
                "lowBat": None,
                "routerModuleEnabled": False,
                "routerModuleSupported": False,
                "rssiDeviceValue": -82,
                "rssiPeerValue": -97,
                "supportedOptionalFeatures": {
                    "IFeatureRssiValue": True,
                    "IOptionalFeatureDutyCycle": True,
                    "IOptionalFeatureLowBat": False,
                },
                "unreach": False,
            },
            "1": {
                "actionParameter": "NOT_CUSTOMISABLE",
                "binaryBehaviorType": "NORMALLY_OPEN",
                "channelRole": "DOOR_LOCK_SENSOR",
                "corrosionPreventionActive": False,
                "deviceId": "3014F7110000000000000026",
                "doorBellSensorEventTimestamp": None,
                "eventDelay": 0,
                "functionalChannelType": "MULTI_MODE_LOCK_INPUT_CHANNEL",
                "glassBroken": True,
                "groupIndex": 1,
                "groups": [],
                "index": 1,
                "label": "",
                "lockState": "LOCKED",
                "multiModeInputMode": "BINARY_BEHAVIOR",
                "supportedOptionalFeatures": {},
                "windowState": "OPEN",
            },
            "3": {
                "channelRole": "DOOR_LOCK_ACTUATOR",
                "deviceId": "3014F7110000000000000026",
                "doorLockActive": False,
                "functionalChannelType": "DOOR_SWITCH_CHANNEL",
                "groupIndex": 3,
                "groups": [],
                "impulseDuration": 111600.0,
                "index": 3,
                "internalLinkConfiguration": {
                    "firstInputAction": "TOGGLE",
                    "internalLinkConfigurationType": "SINGLE_INPUT_DOOR_SWITCH",
                },
                "label": "",
                "multiModeInputMode": "KEY_BEHAVIOR",
                "processing": False,
                "profileMode": "AUTOMATIC",
                "supportedOptionalFeatures": {},
                "userDesiredProfileMode": "AUTOMATIC",
            },
            "4": {
                "channelRole": "DOOR_OPENER_ACTUATOR",
                "deviceId": "3014F7110000000000000026",
                "doorLockActive": False,
                "functionalChannelType": "DOOR_SWITCH_CHANNEL",
                "groupIndex": 4,
                "groups": [],
                "impulseDuration": 0.9,
                "index": 4,
                "internalLinkConfiguration": {
                    "firstInputAction": "LOCK_OPEN",
                    "internalLinkConfigurationType": "SINGLE_INPUT_DOOR_SWITCH",
                },
                "label": "",
                "multiModeInputMode": "SWITCH_BEHAVIOR",
                "processing": False,
                "profileMode": "AUTOMATIC",
                "supportedOptionalFeatures": {},
                "userDesiredProfileMode": "AUTOMATIC",
            },
            "5": {
                "authorized": True,
                "channelRole": "DOOR_LOCK_ACTUATOR",
                "deviceId": "3014F7110000000000000026",
                "functionalChannelType": "ACCESS_AUTHORIZATION_CHANNEL",
                "groupIndex": 3,
                "groups": [],
                "index": 5,
                "label": "",
                "supportedOptionalFeatures": {},
            },
            "9": {
                "authorized": True,
                "channelRole": "DOOR_OPENER_ACTUATOR",
                "deviceId": "3014F7110000000000000026",
                "functionalChannelType": "ACCESS_AUTHORIZATION_CHANNEL",
                "groupIndex": 4,
                "groups": [],
                "index": 9,
                "label": "",
                "supportedOptionalFeatures": {},
            },
        },
        "homeId": "00000000-0000-0000-0000-000000000001",
        "id": "3014F7110000000000000026",
        "label": "Universal Motorschloss Controller",
        "lastStatusUpdate": 1760619002144,
        "liveUpdateState": "LIVE_UPDATE_NOT_SUPPORTED",
        "manufacturerCode": 1,
        "modelId": 546,
        "modelType": "HmIP-FLC",
        "oem": "eQ-3",
        "permanentlyReachable": True,
        "serializedGlobalTradeItemNumber": "3014F7110000000000000026",
        "type": "FULL_FLUSH_LOCK_CONTROLLER",
        "updateState": "UP_TO_DATE",
    }


def _build_full_flush_lock_controller():
    json_data = _full_flush_lock_controller_json()
    device = TYPE_CLASS_MAP[DeviceType.from_str(json_data["type"])](Mock())
    device.from_json(json_data)
    device.load_functionalChannels([], [])
    return device


def test_getTypeFunctionalChannelMap(fake_home: Home):
    for channelType in TYPE_FUNCTIONALCHANNEL_MAP:
        fc = TYPE_FUNCTIONALCHANNEL_MAP[channelType](None, None)
        assert fc != None


def test_full_flush_lock_controller_channel_first_support():
    d = _build_full_flush_lock_controller()

    assert isinstance(d, FullFlushLockController)
    assert d.lockState == LockState.LOCKED
    assert d.glassBroken is True
    assert d.doorLockActive is False
    assert d.impulseDuration == 0.9
    assert d.processing is False

    lock_sensor_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.MULTI_MODE_LOCK_INPUT_CHANNEL and ch.index == 1
    )
    door_lock_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.DOOR_SWITCH_CHANNEL and ch.index == 3
    )
    door_opener_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.DOOR_SWITCH_CHANNEL and ch.index == 4
    )
    authorization_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.ACCESS_AUTHORIZATION_CHANNEL and ch.index == 5
    )

    assert isinstance(lock_sensor_channel, MultiModeLockInputChannel)
    assert lock_sensor_channel.channelRole == "DOOR_LOCK_SENSOR"
    assert lock_sensor_channel.lockState == LockState.LOCKED
    assert lock_sensor_channel.glassBroken is True

    assert isinstance(door_lock_channel, DoorSwitchChannel)
    assert door_lock_channel.channelRole == "DOOR_LOCK_ACTUATOR"
    assert door_lock_channel.multiModeInputMode == MultiModeInputMode.KEY_BEHAVIOR

    assert isinstance(door_opener_channel, DoorSwitchChannel)
    assert door_opener_channel.channelRole == "DOOR_OPENER_ACTUATOR"
    assert door_opener_channel.multiModeInputMode == MultiModeInputMode.SWITCH_BEHAVIOR

    assert isinstance(authorization_channel, AccessAuthorizationChannel)
    assert authorization_channel.authorized is True

    with patch(
        "homematicip.commands.functional_channel_commands.start_impulse_async",
        new_callable=AsyncMock,
    ) as patched:
        d.send_start_impulse()

    patched.assert_awaited_once_with(d._connection, d.id, 4)


def test_full_flush_lock_controller_pull_latch():
    d = _build_full_flush_lock_controller()

    door_opener_auth_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.ACCESS_AUTHORIZATION_CHANNEL
        and ch.channelRole == "DOOR_OPENER_ACTUATOR"
    )
    assert isinstance(door_opener_auth_channel, AccessAuthorizationChannel)
    assert door_opener_auth_channel.index == 9

    with patch(
        "homematicip.commands.functional_channel_commands.pull_latch_async",
        new_callable=AsyncMock,
    ) as patched:
        door_opener_auth_channel.pull_latch()

    patched.assert_awaited_once_with(d._connection, d.id, 9, None)


def test_full_flush_lock_controller_pull_latch_with_pin():
    d = _build_full_flush_lock_controller()

    door_opener_auth_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.ACCESS_AUTHORIZATION_CHANNEL
        and ch.channelRole == "DOOR_OPENER_ACTUATOR"
    )

    with patch(
        "homematicip.commands.functional_channel_commands.pull_latch_async",
        new_callable=AsyncMock,
    ) as patched:
        door_opener_auth_channel.pull_latch("1234")

    patched.assert_awaited_once_with(d._connection, d.id, 9, "1234")


@pytest.mark.asyncio
async def test_pull_latch_sends_empty_string_when_no_pin():
    """The cloud rejects a null or missing authorizationPin with INVALID_REQUEST,
    so an unset PIN has to go out as an empty string."""
    connection = AsyncMock()

    await functional_channel_commands.pull_latch_async(connection, "device-id", 9)

    connection.async_post.assert_awaited_once_with(
        "device/control/pullLatch",
        {"channelIndex": 9, "deviceId": "device-id", "authorizationPin": ""},
    )


@pytest.mark.asyncio
async def test_pull_latch_forwards_pin():
    connection = AsyncMock()

    await functional_channel_commands.pull_latch_async(connection, "device-id", 9, "1234")

    connection.async_post.assert_awaited_once_with(
        "device/control/pullLatch",
        {"channelIndex": 9, "deviceId": "device-id", "authorizationPin": "1234"},
    )


def test_full_flush_lock_controller_device_set_door_lock_active():
    d = _build_full_flush_lock_controller()

    with patch(
        "homematicip.commands.functional_channel_commands.set_door_lock_active_async",
        new_callable=AsyncMock,
    ) as patched:
        d.set_door_lock_active(True)

    patched.assert_awaited_once_with(d._connection, d.id, 3, True, None)


@pytest.mark.asyncio
async def test_full_flush_lock_controller_device_set_door_lock_active_async():
    d = _build_full_flush_lock_controller()

    with patch(
        "homematicip.commands.functional_channel_commands.set_door_lock_active_async",
        new_callable=AsyncMock,
    ) as patched:
        await d.set_door_lock_active_async(False, "1234")

    patched.assert_awaited_once_with(d._connection, d.id, 3, False, "1234")


def test_full_flush_lock_controller_set_door_lock_active():
    d = _build_full_flush_lock_controller()

    door_lock_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.DOOR_SWITCH_CHANNEL
        and ch.channelRole == "DOOR_LOCK_ACTUATOR"
    )
    assert isinstance(door_lock_channel, DoorSwitchChannel)
    assert door_lock_channel.index == 3

    with patch(
        "homematicip.commands.functional_channel_commands.set_door_lock_active_async",
        new_callable=AsyncMock,
    ) as patched:
        door_lock_channel.set_door_lock_active(True)

    patched.assert_awaited_once_with(d._connection, d.id, 3, True, None)


def test_full_flush_lock_controller_set_door_lock_active_with_pin():
    d = _build_full_flush_lock_controller()

    door_lock_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.DOOR_SWITCH_CHANNEL
        and ch.channelRole == "DOOR_LOCK_ACTUATOR"
    )

    with patch(
        "homematicip.commands.functional_channel_commands.set_door_lock_active_async",
        new_callable=AsyncMock,
    ) as patched:
        door_lock_channel.set_door_lock_active(False, "1234")

    patched.assert_awaited_once_with(d._connection, d.id, 3, False, "1234")


@pytest.mark.asyncio
async def test_set_door_lock_active_without_pin_uses_plain_endpoint():
    connection = AsyncMock()

    await functional_channel_commands.set_door_lock_active_async(
        connection, "device-id", 3, True
    )

    connection.async_post.assert_awaited_once_with(
        "device/control/setDoorLockActive",
        {"deviceId": "device-id", "channelIndex": 3, "doorLockActive": True},
    )


@pytest.mark.asyncio
async def test_set_door_lock_active_with_pin_uses_authorization_endpoint():
    connection = AsyncMock()

    await functional_channel_commands.set_door_lock_active_async(
        connection, "device-id", 3, False, "1234"
    )

    connection.async_post.assert_awaited_once_with(
        "device/control/setDoorLockActiveWithAuthorization",
        {
            "deviceId": "device-id",
            "channelIndex": 3,
            "doorLockActive": False,
            "authorizationPin": "1234",
        },
    )


@pytest.mark.asyncio
async def test_set_door_lock_active_empty_pin_still_uses_authorization_endpoint():
    connection = AsyncMock()

    await functional_channel_commands.set_door_lock_active_async(
        connection, "device-id", 3, True, ""
    )

    connection.async_post.assert_awaited_once_with(
        "device/control/setDoorLockActiveWithAuthorization",
        {
            "deviceId": "device-id",
            "channelIndex": 3,
            "doorLockActive": True,
            "authorizationPin": "",
        },
    )


def test_full_flush_door_controller(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711000000000000FDC1")

    assert isinstance(d, FullFlushDoorController)
    assert d.modelType == "HmIP-FDC"
    assert d.impulseDuration == 3.0
    assert d.processing is False

    opener_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.DOOR_SWITCH_CHANNEL
        and ch.index == 3
    )
    assert isinstance(opener_channel, DoorSwitchChannel)
    assert opener_channel.channelRole == "DOOR_OPENER_ACTUATOR"
    assert opener_channel.impulseDuration == 3.0

    input_channels = [
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.MULTI_MODE_LOCK_INPUT_CHANNEL
    ]
    assert len(input_channels) == 2
    assert all(isinstance(ch, MultiModeLockInputChannel) for ch in input_channels)

    auth_channel = next(
        ch
        for ch in d.functionalChannels
        if ch.functionalChannelType == FunctionalChannelType.ACCESS_AUTHORIZATION_CHANNEL
    )
    assert isinstance(auth_channel, AccessAuthorizationChannel)
    assert auth_channel.channelRole == "DOOR_OPENER_ACTUATOR"
    assert auth_channel.authorized is True

    with patch(
        "homematicip.commands.functional_channel_commands.start_impulse_async",
        new_callable=AsyncMock,
    ) as patched:
        d.send_start_impulse()

    patched.assert_awaited_once_with(d._connection, d.id, 3)


def test_room_control_device(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711000BBBB000000000")
    assert isinstance(d, RoomControlDevice)
    assert d.vaporAmount == 10.662700840292974
    assert d.temperatureOffset == 0.0
    assert d.setPointTemperature == 20.0
    assert d.actualTemperature == 23.0
    assert str(d) == (
        "ALPHA-IP-RBG Raumbediengerät lowBat(False) unreach(False) rssiDeviceValue(-45) "
        "rssiPeerValue(-54) configPending(False) dutyCycle(False) operationLockActive(False) "
        "actualTemperature(23.0) humidity(52) vaporAmount(10.662700840292974) setPointTemperature(20.0)"
    )


def test_room_control_device_analog(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711000000BBBB000005")
    assert isinstance(d, RoomControlDeviceAnalog)
    assert d.temperatureOffset == 0.0
    assert d.setPointTemperature == 23.0
    assert d.actualTemperature == 23.3
    assert str(d) == (
        "ALPHA-IP-RBGa Raumbediengerät Analog lowBat(False) unreach(False) rssiDeviceValue(-41) "
        "rssiPeerValue(-29) configPending(False) dutyCycle(False) actualTemperature(23.3) "
        "setPointTemperature(23.0) temperatureOffset(0.0)"
    )


def test_acceleration_sensor(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000031")
    assert isinstance(d, AccelerationSensor)
    assert d.accelerationSensorEventFilterPeriod == 3.0
    assert d.accelerationSensorMode == AccelerationSensorMode.FLAT_DECT
    assert (
            d.accelerationSensorNeutralPosition
            == AccelerationSensorNeutralPosition.VERTICAL
    )
    assert (
            d.accelerationSensorSensitivity == AccelerationSensorSensitivity.SENSOR_RANGE_4G
    )
    assert d.accelerationSensorTriggerAngle == 45
    assert d.accelerationSensorTriggered is True
    assert d.notificationSoundTypeHighToLow == NotificationSoundType.SOUND_LONG
    assert d.notificationSoundTypeLowToHigh == NotificationSoundType.SOUND_LONG
    assert str(d) == (
        "HmIP-SAM Garagentor lowBat(False) unreach(False) "
        "rssiDeviceValue(-88) rssiPeerValue(None) configPending(False)"
        " dutyCycle(False) accelerationSensorEventFilterPeriod(3.0)"
        " accelerationSensorMode(FLAT_DECT) accelerationSensorNeutralPosition(VERTICAL)"
        " accelerationSensorSensitivity(SENSOR_RANGE_4G) accelerationSensorTriggerAngle(45)"
        " accelerationSensorTriggered(True) notificationSoundTypeHighToLow(SOUND_LONG)"
        " notificationSoundTypeLowToHigh(SOUND_LONG)"
    )
    with no_ssl_verification():
        d.set_acceleration_sensor_event_filter_period(10.0)
        d.set_acceleration_sensor_mode(AccelerationSensorMode.ANY_MOTION)
        d.set_acceleration_sensor_neutral_position(
            AccelerationSensorNeutralPosition.HORIZONTAL
        )
        d.set_acceleration_sensor_sensitivity(
            AccelerationSensorSensitivity.SENSOR_RANGE_2G
        )
        d.set_acceleration_sensor_trigger_angle(30)
        d.set_notification_sound_type(NotificationSoundType.SOUND_SHORT, True)
        d.set_notification_sound_type(NotificationSoundType.SOUND_SHORT_SHORT, False)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000031")
        assert d.accelerationSensorEventFilterPeriod == 10.0
        assert d.accelerationSensorMode == AccelerationSensorMode.ANY_MOTION
        assert (
                d.accelerationSensorNeutralPosition
                == AccelerationSensorNeutralPosition.HORIZONTAL
        )
        assert (
                d.accelerationSensorSensitivity
                == AccelerationSensorSensitivity.SENSOR_RANGE_2G
        )
        assert d.accelerationSensorTriggerAngle == 30
        assert d.notificationSoundTypeHighToLow == NotificationSoundType.SOUND_SHORT
        assert (
                d.notificationSoundTypeLowToHigh == NotificationSoundType.SOUND_SHORT_SHORT
        )


def test_tilt_vibration_sensor(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110TILTVIBRATIONSENSOR")
    assert isinstance(d, TiltVibrationSensor)
    assert d.accelerationSensorEventFilterPeriod == 0.5
    assert d.accelerationSensorMode == AccelerationSensorMode.FLAT_DECT
    assert (
            d.accelerationSensorSensitivity == AccelerationSensorSensitivity.SENSOR_RANGE_2G
    )
    assert d.accelerationSensorTriggerAngle == 45
    assert d.accelerationSensorTriggered is True
    assert str(d) == (
        "HmIP-STV Garage Neigungs- und Erschütterungssensor lowBat(False) unreach(False)"
        " rssiDeviceValue(-59) rssiPeerValue(None) configPending(False) dutyCycle(False)"
        " accelerationSensorEventFilterPeriod(0.5) accelerationSensorMode(FLAT_DECT) "
        "accelerationSensorSensitivity(SENSOR_RANGE_2G) accelerationSensorTriggerAngle(45)"
        " accelerationSensorTriggered(True)"
    )
    with no_ssl_verification():
        d.set_acceleration_sensor_event_filter_period(10.0)
        d.set_acceleration_sensor_mode(AccelerationSensorMode.ANY_MOTION)
        d.set_acceleration_sensor_sensitivity(
            AccelerationSensorSensitivity.SENSOR_RANGE_4G
        )
        d.set_acceleration_sensor_trigger_angle(30)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110TILTVIBRATIONSENSOR")
        assert d.accelerationSensorEventFilterPeriod == 10.0
        assert d.accelerationSensorMode == AccelerationSensorMode.ANY_MOTION
        assert (
                d.accelerationSensorSensitivity
                == AccelerationSensorSensitivity.SENSOR_RANGE_4G
        )
        assert d.accelerationSensorTriggerAngle == 30


def test_temperature_tilt_vibration_sensor(fake_home: Home):
    """ELV-SH-TACO combines a temperature channel with a tilt/vibration channel."""
    d = fake_home.search_device_by_id("3014F711000000000000TACO")
    assert isinstance(d, TemperatureTiltVibrationSensor)
    assert d.modelType == "ELV-SH-TACO"
    assert d.actualTemperature == 22.9
    assert d.accelerationSensorMode == AccelerationSensorMode.ANY_MOTION
    assert d.accelerationSensorTriggered is True

    temperature_channel = d.functionalChannels[1]
    assert isinstance(temperature_channel, TemperatureSensorChannel)
    assert temperature_channel.actualTemperature == 22.9
    assert d.functionalChannels[2].tiltState == "NON_NEUTRAL"


def test_ultrasonic_distance_sensor(fake_home: Home):
    """ELV-SH-DUSI reports a distance and, when activated, a height derived from it."""
    d = fake_home.search_device_by_id("3014F711000000000000DUSI")
    assert isinstance(d, UltrasonicDistanceSensor)
    assert d.modelType == "ELV-SH-DUSI"
    assert d.distance == 150.0
    assert d.calculatedHeight == 500.0
    assert d.heightActivated is True
    assert d.referenceHeight == 650.0

    distance_channel = d.functionalChannels[1]
    assert isinstance(distance_channel, DistanceSensorChannel)
    assert distance_channel.distance == 150.0
    assert distance_channel.calculatedHeight == 500.0
    assert distance_channel.referenceHeight == 650.0
    assert distance_channel.measuringInterval == 30
    assert distance_channel.distanceSensorVoltage == "SENSOR_VOLTAGE_3_3"


def test_multi_io_box(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711ABCD0ABCD000002")
    assert isinstance(d, MultiIOBox)
    assert d.on is True
    assert d.functionalChannels[2].on is False
    assert d.analogOutputLevel == 12.5
    assert d.functionalChannels[5].analogOutputLevel == 12.5
    assert str(d) == (
        "HmIP-MIOB Multi IO Box lowBat(None) unreach(False) "
        "rssiDeviceValue(-79) rssiPeerValue(None) configPending(False) "
        "dutyCycle(False) on(True) profileMode(None) "
        "userDesiredProfileMode(AUTOMATIC) analogOutputLevel(12.5)"
    )

    with no_ssl_verification():
        assert d.functionalChannels[1].on is True
        d.turn_off(1)
        fake_home.get_current_state()
        assert d.functionalChannels[1].on is False


def test_full_flush_contact_interface(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000029")
    assert isinstance(d, FullFlushContactInterface)
    assert d.binaryBehaviorType == BinaryBehaviorType.NORMALLY_CLOSE
    assert d.windowState == WindowState.CLOSED
    assert d.multiModeInputMode == MultiModeInputMode.KEY_BEHAVIOR
    assert str(d) == (
        "HmIP-FCI1 Kontakt-Schnittstelle Unterputz – 1-fach lowBat(False) unreach(False) rssiDeviceValue(-46) "
        "rssiPeerValue(None) configPending(False) "
        "dutyCycle(False) binaryBehaviorType(NORMALLY_CLOSE) multiModeInputMode(KEY_BEHAVIOR) windowState(CLOSED)"
    )


def test_full_flush_contact_interface6(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000056775")
    assert isinstance(d, FullFlushContactInterface6)

    assert (
            d.functionalChannels[3].binaryBehaviorType == BinaryBehaviorType.NORMALLY_CLOSE
    )
    assert d.functionalChannels[3].windowState == WindowState.OPEN
    assert d.functionalChannels[3].multiModeInputMode == MultiModeInputMode.KEY_BEHAVIOR

    assert (
            d.functionalChannels[6].binaryBehaviorType == BinaryBehaviorType.NORMALLY_CLOSE
    )
    assert d.functionalChannels[6].windowState == None
    assert d.functionalChannels[6].multiModeInputMode == MultiModeInputMode.KEY_BEHAVIOR

    assert str(d) == (
        "HmIP-FCI6 Licht Flur lowBat(None) unreach(None) rssiDeviceValue(None) rssiPeerValue(None) "
        "configPending(False) dutyCycle(None)"
    )


def test_wired_input_16(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000DRI16")
    assert isinstance(d, WiredInput32)  # DRI16 uses same class as DRI32

    # Test first channel (configured as window sensor, closed)
    assert d.functionalChannels[1].binaryBehaviorType == BinaryBehaviorType.NORMALLY_CLOSE
    assert d.functionalChannels[1].windowState == WindowState.CLOSED
    assert d.functionalChannels[1].multiModeInputMode == MultiModeInputMode.BINARY_BEHAVIOR

    # Test channel 10 (configured as window sensor, open)
    assert d.functionalChannels[10].binaryBehaviorType == BinaryBehaviorType.NORMALLY_CLOSE
    assert d.functionalChannels[10].windowState == WindowState.OPEN
    assert d.functionalChannels[10].multiModeInputMode == MultiModeInputMode.BINARY_BEHAVIOR

    # Verify all 16 input channels exist (indices 1-16, plus channel 0)
    assert len(d.functionalChannels) == 17


def test_full_flush_input_switch(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000HmIPFSI16")
    assert isinstance(d, FullFlushInputSwitch)
    assert d.binaryBehaviorType == BinaryBehaviorType.NORMALLY_CLOSE
    assert d.on == True
    assert d.multiModeInputMode == MultiModeInputMode.KEY_BEHAVIOR
    assert d.profileMode == ProfileMode.AUTOMATIC
    assert d.userDesiredProfileMode == ProfileMode.AUTOMATIC
    assert str(d) == (
        "HmIP-FSI16 Wohnzimmer Beleuchtung lowBat(None) unreach(False) rssiDeviceValue(-57) "
        "rssiPeerValue(-54) configPending(False) dutyCycle(False) deviceOverheated(False) "
        "binaryBehaviorType(NORMALLY_CLOSE) multiModeInputMode(KEY_BEHAVIOR) on(True) "
        "profileMode(AUTOMATIC) userDesiredProfileMode(AUTOMATIC) on(True) profileMode(AUTOMATIC) "
        "userDesiredProfileMode(AUTOMATIC)"
    )


def test_full_flush_input_switch_compact(fake_home: Home):
    """HmIP-FSI6 reports FULL_FLUSH_INPUT_SWITCH_COMPACT, not FULL_FLUSH_INPUT_SWITCH."""
    d = fake_home.search_device_by_id("3014F71100000000HmIPFSI6")
    assert isinstance(d, FullFlushInputSwitch)
    assert d.modelType == "HmIP-FSI6"
    assert (
        d.functionalChannels[1].functionalChannelType
        == "MULTI_MODE_INPUT_SWITCH_CHANNEL"
    )


def test_shutter_device(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000001")
    assert isinstance(d, ShutterContact)
    assert d.label == "Fenster"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 37, 34, 304000)
    assert d.manufacturerCode == 1
    assert d.modelId == 258
    assert d.modelType == "HMIP-SWDO"
    assert d.oem == "eQ-3"
    assert d.windowState == WindowState.CLOSED
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000001"
    assert d.availableFirmwareVersion == "1.16.8"
    assert d.firmwareVersion == "1.16.8"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -64
    assert d.rssiPeerValue is None
    assert d.dutyCycle is False
    assert d.configPending is False
    assert (
            str(d)
            == "HMIP-SWDO Fenster lowBat(False) unreach(False) rssiDeviceValue(-64) rssiPeerValue(None) configPending(False) dutyCycle(False) sabotage(False) windowState(CLOSED)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000000001"]
    )
    d = fake_home.search_device_by_id("3014F7110000000000000005")
    assert d.windowState == WindowState.OPEN
    assert d.lastStatusUpdate is None
    assert (
            d.set_router_module_enabled(True) is False
    )  # Shutter contact won't support this


def test_shutter_device_magnetic(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000005551")
    assert isinstance(d, ShutterContactMagnetic)
    assert d.label == "Eingangstürkontakt"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 37, 34, 304000)
    assert d.manufacturerCode == 1
    assert d.modelId == 340
    assert d.modelType == "HmIP-SWDM"
    assert d.oem == "eQ-3"
    assert d.windowState == WindowState.CLOSED
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000005551"
    assert d.availableFirmwareVersion == "0.0.0"
    assert d.firmwareVersion == "1.2.12"
    assert d.firmwareVersionInteger == 66060
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -73
    assert d.rssiPeerValue is None
    assert d.dutyCycle is False
    assert d.configPending is False
    assert (
            str(d)
            == "HmIP-SWDM Eingangstürkontakt lowBat(False) unreach(False) rssiDeviceValue(-73) rssiPeerValue(None) configPending(False) dutyCycle(False) windowState(CLOSED)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000005551"]
    )


def test_shutter_contact_optical_plus(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110SHUTTER_OPTICAL")
    assert isinstance(d, ShutterContactOpticalPlus)
    assert d.label == "Sitzplatztüre"
    assert d.windowState == WindowState.CLOSED
    assert d.serializedGlobalTradeItemNumber == "3014F7110SHUTTER_OPTICAL"
    assert str(d) == (
        "HmIP-SWDO-PL Sitzplatztüre lowBat(False) unreach(False) rssiDeviceValue(-72) "
        "rssiPeerValue(None) configPending(False) dutyCycle(False) sabotage(False) windowState(CLOSED)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110SHUTTER_OPTICAL"]
    )


def test_contact_interface_device(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000064")
    assert isinstance(d, ContactInterface)
    assert d.label == "Schließer Magnet"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 37, 34, 304000)
    assert d.manufacturerCode == 1
    assert d.modelId == 375
    assert d.modelType == "HmIP-SCI"
    assert d.oem == "eQ-3"
    assert d.windowState == WindowState.CLOSED
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000064"
    assert d.availableFirmwareVersion == "1.0.6"
    assert d.firmwareVersion == "1.0.6"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -42
    assert d.rssiPeerValue is None
    assert d.dutyCycle is False
    assert d.configPending is False
    assert d.deviceOverheated is True
    assert d.deviceOverloaded is True
    assert d.deviceUndervoltage is True
    assert d.temperatureOutOfRange is True
    assert d.coProFaulty is True
    assert d.coProRestartNeeded is True
    assert d.coProUpdateFailure is True
    assert str(d) == (
        "HmIP-SCI Schließer Magnet lowBat(False) unreach(False) rssiDeviceValue(-42) rssiPeerValue(None) "
        "configPending(False) dutyCycle(False) coProFaulty(True) coProRestartNeeded(True) "
        "coProUpdateFailure(True) deviceOverheated(True) deviceOverloaded(True) temperatureOutOfRange(True) "
        "deviceUndervoltage(True) sabotage(False) windowState(CLOSED)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000000064"]
    )


def test_pluggable_switch_measuring(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000009")
    assert isinstance(d, SwitchMeasuring)
    assert d.label == "Brunnen"
    assert d.lastStatusUpdate == (
            berlin_time(2018, 4, 23, 22, 36, 26, 303000)
    )
    assert d.manufacturerCode == 1
    assert d.modelId == 262
    assert d.modelType == "HMIP-PSM"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000009"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.on is False
    assert d.profileMode == "AUTOMATIC"
    assert d.userDesiredProfileMode == "AUTOMATIC"
    assert d.currentPowerConsumption == 0.0
    assert d.energyCounter == 0.4754
    assert d.lowBat is None
    assert d.routerModuleEnabled is True
    assert d.routerModuleSupported is True
    assert d.rssiDeviceValue == -60
    assert d.rssiPeerValue == -66
    assert d.unreach is False
    assert d.availableFirmwareVersion == "0.0.0"
    assert d.firmwareVersion == "2.6.2"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.dutyCycle is False
    assert d.configPending is False
    assert str(d) == (
        "HMIP-PSM Brunnen lowBat(None) unreach(False) rssiDeviceValue(-60) rssiPeerValue(-66) configPending(False) dutyCycle(False) on(False) profileMode(AUTOMATIC)"
        " userDesiredProfileMode(AUTOMATIC) energyCounter(0.4754) currentPowerConsumption(0.0W)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000000009"]
    )
    with no_ssl_verification():
        d.turn_on()
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000009")
        assert d.on is True
        d.turn_off()
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000009")
        assert d.on is False
        d.id = "INVALID_ID"
        result = d.turn_off()
        assert not result.success


def test_smoke_detector(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000020")
    assert isinstance(d, SmokeDetector)
    assert d.label == "Rauchwarnmelder3"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 6, 5, 24, 824000)
    assert d.manufacturerCode == 1
    assert d.modelId == 296
    assert d.modelType == "HmIP-SWSD-2"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000020"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -54
    assert d.rssiPeerValue is None
    assert d.unreach is False
    assert d.smokeDetectorAlarmType == SmokeDetectorAlarmType.IDLE_OFF
    assert d.chamberDegraded is False
    assert d.dirtLevel == 0.0
    assert d.smokeDetectorGroupAssignment == ["NO_GROUP"]
    assert d.smokeEventRepeatingActive is False
    assert d.lastSmokeAlarmTimestamp is None
    assert d.lastSmokeTestTimestamp is None
    assert d.smokeAlarmCounter is None
    assert d.smokeTestCounter is None
    assert d.availableFirmwareVersion == "0.0.0"
    assert d.firmwareVersion == "1.0.11"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.configPending is False
    assert (
            str(d)
            == "HmIP-SWSD-2 Rauchwarnmelder3 lowBat(False) unreach(False) rssiDeviceValue(-54) rssiPeerValue(None) configPending(False) dutyCycle(False) smokeDetectorAlarmType(IDLE_OFF) chamberDegraded(False) dirtLevel(0.0) smokeDetectorGroupAssignment(['NO_GROUP']) smokeEventRepeatingActive(False) lastSmokeAlarmTimestamp(None) lastSmokeTestTimestamp(None) smokeAlarmCounter(None) smokeTestCounter(None)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000000020"]
    )


def test_wall_mounted_thermostat_pro(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000022")
    assert isinstance(d, WallMountedThermostatPro)
    assert d.id == "3014F7110000000000000022"
    assert d.label == "Wandthermostat"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 48, 54, 382000)
    assert d.manufacturerCode == 1
    assert d.modelId == 297
    assert d.modelType == "HmIP-WTH-2"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000022"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.humidity == 43
    assert d.vaporAmount == 6.177718198711658
    assert d.setPointTemperature == 5.0
    assert d.display == ClimateControlDisplay.ACTUAL_HUMIDITY
    assert d.temperatureOffset == 0.0
    assert d.lowBat is False
    assert d.operationLockActive is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -76
    assert d.rssiPeerValue == -63
    assert d.unreach is False
    assert d.dutyCycle is False
    assert d.availableFirmwareVersion == "0.0.0"
    assert d.firmwareVersion == "1.8.0"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert str(d) == (
        "HmIP-WTH-2 Wandthermostat lowBat(False) unreach(False) rssiDeviceValue(-76) rssiPeerValue(-63)"
        " configPending(False) dutyCycle(False) operationLockActive(False)"
        " actualTemperature(24.7) humidity(43) vaporAmount(6.177718198711658) setPointTemperature(5.0)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000000022"]
    )
    with no_ssl_verification():
        d.set_display(ClimateControlDisplay.ACTUAL)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000022")
        assert d.display == ClimateControlDisplay.ACTUAL
        d.id = "INVALID_ID"
        result = d.set_display(ClimateControlDisplay.ACTUAL)
        assert not result.success

    d = fake_home.search_device_by_id("3014F7110000000000000WTH")
    assert isinstance(d, WallMountedThermostatPro)
    assert d.id == "3014F7110000000000000WTH"


def test_wall_mounted_glass_thermostat(fake_home: Home):
    d = fake_home.search_device_by_id("3014F71100000000000000WGT")
    assert isinstance(d, WallMountedThermostatPro)
    assert d.deviceType == DeviceType.WALL_MOUNTED_GLASS_THERMOSTAT
    assert d.modelType == "HmIP-WGT"
    assert d.label.strip() == "Thermostat EG Wohnzimmer"
    assert d.actualTemperature == 19.2
    assert d.setPointTemperature == 22.0
    assert d.humidity == 47
    assert d.display == ClimateControlDisplay.ACTUAL


def test_heating_thermostat(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000015")
    assert isinstance(d, HeatingThermostat)
    assert d.label == "Wohnzimmer-Heizung"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 5, 50, 325000)
    assert d.manufacturerCode == 1
    assert d.modelId == 269
    assert d.modelType == "HMIP-eTRV"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000015"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.setPointTemperature == 5.0
    assert d.temperatureOffset == 0.0
    assert d.valvePosition == 0.0
    assert d.valveState == ValveState.ADAPTION_DONE
    assert d.lowBat is False
    assert d.operationLockActive is True
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -65
    assert d.rssiPeerValue == -66
    assert d.unreach is False
    assert d.automaticValveAdaptionNeeded is False
    assert d.availableFirmwareVersion == "2.0.2"
    assert d.firmwareVersion == "2.0.2"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.valveActualTemperature == 20.0
    assert str(d) == (
        "HMIP-eTRV Wohnzimmer-Heizung lowBat(False) unreach(False) "
        "rssiDeviceValue(-65) rssiPeerValue(-66) configPending(False) "
        "dutyCycle(False) operationLockActive(True) valvePosition(0.0) "
        "valveState(ADAPTION_DONE) temperatureOffset(0.0) "
        "setPointTemperature(5.0) valveActualTemperature(20.0)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000000015"]
    )
    with no_ssl_verification():
        d.set_operation_lock(False)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000015")
        assert d.operationLockActive is False
        d.id = "INVALID_ID"
        result = d.set_operation_lock(True)
        assert not result.success


def test_heating_thermostat_etrv_i9f(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711000000000ETRVI9F")
    assert isinstance(d, HeatingThermostat)


def test_heating_thermostat_compact(fake_home: Home):
    d = fake_home.search_device_by_id("3014F71100000000ABCDEF10")
    assert isinstance(d, HeatingThermostatCompact)
    assert d.label == "Wohnzimmer 3"
    assert d.modelType == "HmIP-eTRV-C"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F71100000000ABCDEF10"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.setPointTemperature == 21.0
    assert d.temperatureOffset == 0.0
    assert d.valvePosition == 0.0
    assert d.valveState == ValveState.ADAPTION_DONE
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -47
    assert d.rssiPeerValue == -50
    assert d.unreach is False
    assert d.automaticValveAdaptionNeeded is False
    assert d.valveActualTemperature == 21.6
    assert str(d) == (
        "HmIP-eTRV-C Wohnzimmer 3 lowBat(False) unreach(False) rssiDeviceValue(-47) "
        "rssiPeerValue(-50) configPending(False) dutyCycle(False) sabotage(None) "
        "valvePosition(0.0) valveState(ADAPTION_DONE) temperatureOffset(0.0) "
        "setPointTemperature(21.0) valveActualTemperature(21.6)"
    )

    d = fake_home.search_device_by_id("3014F7110000000000ETRVCL")
    assert isinstance(d, HeatingThermostatCompact)


def test_heating_thermostat_evo(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000E70")
    assert isinstance(d, HeatingThermostatEvo)
    assert d.label == "Wohnzimmer 4"
    assert d.modelType == "HmIP-eTRV-E"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000E70"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.setPointTemperature == 19.0
    assert d.temperatureOffset == 0.5
    assert d.valvePosition == 0.33
    assert d.valveState == ValveState.ADAPTION_DONE
    assert d.operationLockActive is False
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -64
    assert d.rssiPeerValue == -67
    assert d.unreach is False
    assert d.automaticValveAdaptionNeeded is False
    assert d.valveActualTemperature == 18.7
    assert str(d) == (
        "HmIP-eTRV-E Wohnzimmer 4 lowBat(False) unreach(False) rssiDeviceValue(-64) "
        "rssiPeerValue(-67) configPending(False) dutyCycle(False) mountingOrientation(RIGHT) operationLockActive(False) "
        "valvePosition(0.33) valveState(ADAPTION_DONE) temperatureOffset(0.5) "
        "setPointTemperature(19.0) valveActualTemperature(18.7)"
    )


def test_heating_thermostat_three(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000027")
    assert isinstance(d, HeatingThermostat)
    assert d.label == "Heizkoerper"
    assert d.modelType == "HmIP-eTRV-3"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000027"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.setPointTemperature == 20.0
    assert d.temperatureOffset == 0.0
    assert d.valvePosition == 0.0
    assert d.valveState == ValveState.ADAPTION_DONE
    assert d.operationLockActive is False
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -50
    assert d.rssiPeerValue == -49
    assert d.unreach is False
    assert d.automaticValveAdaptionNeeded is False
    assert d.valveActualTemperature == 21.5
    assert str(d) == (
        "HmIP-eTRV-3 Heizkoerper lowBat(False) unreach(False) rssiDeviceValue(-50) "
        "rssiPeerValue(-49) configPending(False) dutyCycle(False) mountingOrientation(RIGHT) operationLockActive(False) "
        "valvePosition(0.0) valveState(ADAPTION_DONE) temperatureOffset(0.0) "
        "setPointTemperature(20.0) valveActualTemperature(21.5)"
    )


def test_heating_thermostat_flex(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000028")
    assert isinstance(d, HeatingThermostat)
    assert d.label == "Heizkoerperthermostat"
    assert d.modelType == "HmIP-eTRV-F"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F7110000000000000028"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.setPointTemperature == 18.0
    assert d.temperatureOffset == 0.0
    assert d.valvePosition == 0.0
    assert d.valveState == ValveState.ADAPTION_DONE
    assert d.operationLockActive is False
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -76
    assert d.rssiPeerValue == -72
    assert d.unreach is False
    assert d.automaticValveAdaptionNeeded is False
    assert d.valveActualTemperature == 20.4
    assert str(d) == (
        "HmIP-eTRV-F Heizkoerperthermostat lowBat(False) unreach(False) rssiDeviceValue(-76) "
        "rssiPeerValue(-72) configPending(False) dutyCycle(False) operationLockActive(False) "
        "valvePosition(0.0) valveState(ADAPTION_DONE) temperatureOffset(0.0) "
        "setPointTemperature(18.0) valveActualTemperature(20.4)"
    )


def test_temperature_humidity_sensor_outdoor(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711AAAA000000000002")
    assert isinstance(d, TemperatureHumiditySensorOutdoor)
    assert d.label == "Temperatur- und Luftfeuchtigkeitssensor - außen"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 5, 50, 325000)
    assert d.manufacturerCode == 1
    assert d.modelId == 314
    assert d.modelType == "HmIP-STHO"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F711AAAA000000000002"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.humidity == 70
    assert d.vaporAmount == 6.177718198711658
    assert d.actualTemperature == 15.1
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -55
    assert d.rssiPeerValue is None
    assert d.unreach is False
    assert d.configPending is False
    assert d.dutyCycle is False
    assert str(d) == (
        "HmIP-STHO Temperatur- und Luftfeuchtigkeitssensor - außen lowBat(False) unreach(False)"
        " rssiDeviceValue(-55) rssiPeerValue(None) configPending(False)"
        " dutyCycle(False) actualTemperature(15.1) humidity(70) vaporAmount(6.177718198711658)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F711AAAA000000000002"]
    )


def test_weather_sensor_pro(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711AAAA000000000001")
    assert isinstance(d, WeatherSensorPro)
    assert d.label == "Wettersensor - pro"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 5, 50, 325000)
    assert d.manufacturerCode == 1
    assert d.modelId == 352
    assert d.modelType == "HmIP-SWO-PR"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F711AAAA000000000001"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.availableFirmwareVersion == "0.0.0"
    assert d.firmwareVersion == "1.0.10"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.humidity == 65
    assert d.vaporAmount == 6.177718198711658
    assert d.illumination == 4153.0
    assert d.illuminationThresholdSunshine == 10.0
    assert d.raining is False
    assert d.storm is False
    assert d.sunshine is True
    assert d.todayRainCounter == 6.5
    assert d.todaySunshineDuration == 100
    assert d.totalRainCounter == 6.5
    assert d.totalSunshineDuration == 100
    assert d.weathervaneAlignmentNeeded is False
    assert d.windDirection == 295.0
    assert d.windDirectionVariation == 56.25
    assert d.windSpeed == 2.6
    assert d.windValueType == WindValueType.AVERAGE_VALUE
    assert d.yesterdayRainCounter == 0.0
    assert d.yesterdaySunshineDuration == 0
    assert d.actualTemperature == 15.4
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -68
    assert d.rssiPeerValue is None
    assert d.unreach is False
    assert d.configPending is False
    assert d.dutyCycle is False
    assert str(d) == (
        "HmIP-SWO-PR Wettersensor - pro lowBat(False) unreach(False) rssiDeviceValue(-68)"
        " rssiPeerValue(None) configPending(False) dutyCycle(False)"
        " actualTemperature(15.4) humidity(65) vaporAmount(6.177718198711658)"
        " illumination(4153.0) illuminationThresholdSunshine(10.0)"
        " raining(False) storm(False) sunshine(True) todayRainCounter(6.5) todaySunshineDuration(100)"
        " totalRainCounter(6.5) totalSunshineDuration(100)"
        " weathervaneAlignmentNeeded(False) windDirection(295.0)"
        " windDirectionVariation(56.25) windSpeed(2.6)"
        " windValueType(AVERAGE_VALUE) yesterdayRainCounter(0.0) yesterdaySunshineDuration(0)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F711AAAA000000000001"]
    )


def test_weather_sensor(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711AAAA000000000003")
    assert isinstance(d, WeatherSensor)
    assert d.lastStatusUpdate == berlin_time(2018, 4, 23, 22, 5, 50, 325000)
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -77
    assert d.rssiPeerValue is None
    assert d.unreach is False
    assert d.configPending is False
    assert d.dutyCycle is False
    assert d.availableFirmwareVersion == "0.0.0"
    assert d.firmwareVersion == "1.0.10"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.humidity == 42
    assert d.vaporAmount == 6.177718198711658
    assert d.illumination == 4890.0
    assert d.illuminationThresholdSunshine == 3500.0
    assert d.storm is False
    assert d.sunshine is True
    assert d.todaySunshineDuration == 51
    assert d.totalSunshineDuration == 54
    assert d.windSpeed == 6.6
    assert d.windValueType == WindValueType.MAX_VALUE
    assert d.yesterdaySunshineDuration == 3
    assert d.actualTemperature == 15.2
    assert d.label == "Wettersensor"
    assert d.manufacturerCode == 1
    assert d.modelId == 350
    assert d.modelType == "HmIP-SWO-B"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F711AAAA000000000003"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert str(d) == (
        "HmIP-SWO-B Wettersensor lowBat(False) unreach(False) rssiDeviceValue(-77)"
        " rssiPeerValue(None) configPending(False) dutyCycle(False)"
        " actualTemperature(15.2) humidity(42) vaporAmount(6.177718198711658)"
        " illumination(4890.0) illuminationThresholdSunshine(3500.0) storm(False) sunshine(True)"
        " todaySunshineDuration(51) totalSunshineDuration(54) windSpeed(6.6)"
        " windValueType(MAX_VALUE) yesterdaySunshineDuration(3)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F711AAAA000000000003"]
    )


def test_weather_sensor_plus(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000038")
    assert isinstance(d, WeatherSensorPlus)
    assert d.humidity == 97
    assert d.vaporAmount == 6.177718198711658
    assert d.illumination == 26.4
    assert d.illuminationThresholdSunshine == 3500.0
    assert d.raining is False
    assert d.storm is False
    assert d.sunshine is False
    assert d.todayRainCounter == 3.8999999999999773
    assert d.todaySunshineDuration == 0
    assert d.totalRainCounter == 544.0999999999999
    assert d.totalSunshineDuration == 132057
    assert d.windSpeed == 15.0
    assert d.windValueType == WindValueType.CURRENT_VALUE
    assert d.yesterdayRainCounter == 25.600000000000023
    assert d.yesterdaySunshineDuration == 0
    assert d.actualTemperature == 4.3
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -55
    assert d.rssiPeerValue is None
    assert d.unreach is False
    assert d.configPending is False
    assert d.dutyCycle is False
    assert str(d) == (
        "HmIP-SWO-PL Weather Sensor \u2013 plus lowBat(False) unreach(False) rssiDeviceValue(-55)"
        " rssiPeerValue(None) configPending(False) dutyCycle(False) actualTemperature(4.3)"
        " humidity(97) vaporAmount(6.177718198711658) illumination(26.4)"
        " illuminationThresholdSunshine(3500.0) raining(False) storm(False)"
        " sunshine(False) todayRainCounter(3.8999999999999773) todaySunshineDuration(0)"
        " totalRainCounter(544.0999999999999) totalSunshineDuration(132057) windSpeed(15.0)"
        " windValueType(CURRENT_VALUE) yesterdayRainCounter(25.600000000000023) yesterdaySunshineDuration(0)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F7110000000000000038"]
    )


def test_rotary_handle_sensor(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711AAAA000000000004")
    assert isinstance(d, RotaryHandleSensor)
    assert d.label == "Fenstergriffsensor"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 27, 10, 6, 25, 462000)
    assert d.manufacturerCode == 1
    assert d.modelId == 286
    assert d.modelType == "HmIP-SRH"
    assert d.oem == "eQ-3"
    assert d.windowState == WindowState.TILTED
    assert d.serializedGlobalTradeItemNumber == "3014F711AAAA000000000004"
    assert d.availableFirmwareVersion == "1.2.10"
    assert d.firmwareVersion == "1.2.10"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert d.lowBat is False
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -54
    assert d.rssiPeerValue is None
    assert d.dutyCycle is False
    assert d.configPending is False
    assert str(d) == (
        "HmIP-SRH Fenstergriffsensor lowBat(False) unreach(False) rssiDeviceValue(-54) rssiPeerValue(None) configPending(False) dutyCycle(False)"
        " sabotage(False) windowState(TILTED)"
    )
    assert (
            d._rawJSONData
            == fake_home_download_configuration()["devices"]["3014F711AAAA000000000004"]
    )


def test_dimmer(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711AAAA000000000005")
    assert isinstance(d, BrandDimmer)
    assert d.label == "Schlafzimmerlicht"
    assert d.lastStatusUpdate == berlin_time(2018, 4, 27, 10, 6, 25, 462000)
    assert d.modelId == 290
    assert d.modelType == "HmIP-BDT"
    assert d.oem == "eQ-3"
    assert d.serializedGlobalTradeItemNumber == "3014F711AAAA000000000005"
    assert d.updateState == DeviceUpdateState.UP_TO_DATE
    assert d.profileMode == "AUTOMATIC"
    assert d.userDesiredProfileMode == "AUTOMATIC"
    assert d.dimLevel == 0.0
    assert d.lowBat is None
    assert d.routerModuleEnabled is False
    assert d.routerModuleSupported is False
    assert d.rssiDeviceValue == -44
    assert d.rssiPeerValue == -42
    assert d.unreach is False
    assert d.dutyCycle is False
    assert d.configPending is False
    assert d.availableFirmwareVersion == "0.0.0"
    assert d.firmwareVersion == "1.4.8"
    a, b, c = [int(i) for i in d.firmwareVersion.split(".")]
    assert d.firmwareVersionInteger == (a << 16) | (b << 8) | c
    assert str(d) == (
        "HmIP-BDT Schlafzimmerlicht lowBat(None) unreach(False) rssiDeviceValue(-44) rssiPeerValue(-42) configPending(False) dutyCycle(False) dimLevel(0.0)"
        " profileMode(AUTOMATIC) userDesiredProfileMode(AUTOMATIC)"
    )
    with no_ssl_verification():
        d.set_dim_level(1.0)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711AAAA000000000005")
        assert d.dimLevel == 1.0
        d.set_dim_level(0.5)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711AAAA000000000005")
        assert d.dimLevel == 0.5
        d.id = "INVALID_ID"
        result = d.set_dim_level(0.5)
        assert not result.success


def test_basic_device_functions(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000009")
        assert d.permanentlyReachable is True
        assert d.label == "Brunnen"
        assert d.routerModuleEnabled is True
        assert d.energyCounter == 0.4754
        d.set_label("new label")
        d.set_router_module_enabled(False)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000009")
        assert d.label == "new label"
        assert d.routerModuleEnabled is False
        d.set_label("other label")
        d.set_router_module_enabled(True)
        d.reset_energy_counter()
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000009")
        assert d.label == "other label"
        assert d.routerModuleEnabled is True
        assert d.energyCounter == 0
        d2 = fake_home.search_device_by_id("3014F7110000000000000005")
        d.delete()
        fake_home.get_current_state()
        dNotFound = fake_home.search_device_by_id("3014F7110000000000000009")
        assert dNotFound is None
        assert d2 is fake_home.search_device_by_id(
            "3014F7110000000000000005"
        )  # make sure that the objects got updated and not completely renewed
        # check if the server is answering properly
        result = d.set_label("BLa")
        assert not result.success
        result = d.delete()
        assert not result.success
        result = d.reset_energy_counter()
        assert not result.success
        result = d.set_router_module_enabled(False)
        assert not result.success


def test_external_device(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("HUE00000-0000-0000-0000-000000000008")
        assert isinstance(d, ExternalDevice)
        assert d.connectionType == ConnectionType.EXTERNAL
        assert d.deviceArchetype == DeviceArchetype.EXTERNAL
        assert d.externalService == "HUE"
        assert d.firmwareVersion == "1.88.1"
        assert d.hasCustomLabel == False
        assert d.homeId == "00000000-0000-0000-0000-000000000001"
        assert d.id == "HUE00000-0000-0000-0000-000000000008"
        assert d.label == "Hinten rechts"
        # 1669539365772
        assert d.lastStatusUpdate == berlin_time(2022, 11, 27, 9, 56, 5, 772000)
        assert d.modelType == "LTW013"
        assert d.permanentlyReachable == True
        assert d.supported == True
        assert d.deviceType == DeviceType.EXTERNAL

        assert len(d.functionalChannels) == 2

        fc0 = d.functionalChannels[0]
        fc1 = d.functionalChannels[1]
        assert isinstance(fc0, ExternalBaseChannel)

        assert isinstance(fc1, ExternalUniversalLightChannel)
        assert fc1.channelRole == "UNIVERSAL_LIGHT_ACTUATOR"
        assert fc1.colorTemperature == 3165
        assert fc1.dimLevel == 0.0
        assert fc1.hue == None
        assert fc1.maximumColorTemperature == 6500
        assert fc1.minimalColorTemperature == 2000
        assert fc1.on == False
        assert fc1.saturationLevel == None


def test_hmip_camera_external(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000000CAMDB")
        assert isinstance(d, ExternalDevice)
        assert d.deviceType == DeviceType.HMIP_CAMERA_EXTERNAL
        assert d.modelType == "HmIP-CODB-A"
        assert d.externalService == "HMIP_CAMERA"

        base = d.functionalChannels[0]
        assert isinstance(base, ExternalBaseChannel)
        assert base.unreach is False
        assert base.lowBat is None
        assert base.sabotage is False

        cam = d.functionalChannels[1]
        assert isinstance(cam, ExternalHmipCameraChannel)
        assert cam.channelRole == "CAMERA"
        assert cam.motionDetected is False
        assert cam.motionDetectedByCamera is None
        assert cam.humanDetected is False
        assert cam.noiseDetected is None
        assert cam.doorBellSensorEventTimestamp == 1700000000000
        assert cam.enabledCameraEventPushNotificationTypes == [
            "MOTION",
            "MOTION_BY_CAMERA",
            "NOISE",
            "HUMAN_DETECTED",
        ]

        d = fake_home.search_device_by_id("3014F71100000000000CAMCO")
        cam = d.functionalChannels[1]
        assert cam.motionDetectedByCamera is False
        assert cam.noiseDetected is False
        assert cam.doorBellSensorEventTimestamp is None

        d = fake_home.search_device_by_id("3014F7110000000000CAMCOL")
        light = d.functionalChannels[2]
        assert isinstance(light, ExternalUniversalLightChannel)
        assert light.on is True
        assert light.dimLevel == 1.0
        assert light.minimalColorTemperature == 2000
        assert light.maximumColorTemperature == 6500


def test_all_devices_implemented(fake_home: Home):
    not_implemented = False
    for d in fake_home.devices:
        if type(d) != Device:  # pragma: no cover
            print(f"{d.deviceType} isn't implemented yet")
            not_implemented = True
    assert not_implemented


def test_water_sensor(fake_home: Home):
    with no_ssl_verification():
        d = WaterSensor(fake_home._connection)  # just needed for intellisense
        d = fake_home.search_device_by_id("3014F7110000000000000050")
        assert d.label == "Wassersensor"
        assert d.routerModuleEnabled is False
        assert d.routerModuleSupported is False
        assert d.incorrectPositioned is True
        assert d.acousticAlarmSignal == AcousticAlarmSignal.FREQUENCY_RISING
        assert d.acousticAlarmTiming == AcousticAlarmTiming.ONCE_PER_MINUTE
        assert d.acousticWaterAlarmTrigger == WaterAlarmTrigger.WATER_DETECTION
        assert d.inAppWaterAlarmTrigger == WaterAlarmTrigger.WATER_MOISTURE_DETECTION
        assert d.moistureDetected is False
        assert d.sirenWaterAlarmTrigger == WaterAlarmTrigger.WATER_MOISTURE_DETECTION
        assert d.waterlevelDetected is False
        d.set_acoustic_alarm_timing(AcousticAlarmTiming.SIX_MINUTES)
        d.set_acoustic_alarm_signal(AcousticAlarmSignal.FREQUENCY_ALTERNATING_LOW_HIGH)
        d.set_inapp_water_alarm_trigger(WaterAlarmTrigger.MOISTURE_DETECTION)
        d.set_acoustic_water_alarm_trigger(WaterAlarmTrigger.NO_ALARM)
        d.set_siren_water_alarm_trigger(WaterAlarmTrigger.NO_ALARM)
        assert str(d) == (
            "HmIP-SWD Wassersensor lowBat(False) unreach(False) rssiDeviceValue(-65) rssiPeerValue(None) configPending(False) "
            "dutyCycle(False) incorrectPositioned(True) acousticAlarmSignal(FREQUENCY_RISING) acousticAlarmTiming(ONCE_PER_MINUTE) "
            "acousticWaterAlarmTrigger(WATER_DETECTION) inAppWaterAlarmTrigger(WATER_MOISTURE_DETECTION) moistureDetected(False) "
            "sirenWaterAlarmTrigger(WATER_MOISTURE_DETECTION) waterlevelDetected(False)"
        )
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000050")
        assert d.acousticAlarmTiming == AcousticAlarmTiming.SIX_MINUTES
        assert (
                d.acousticAlarmSignal == AcousticAlarmSignal.FREQUENCY_ALTERNATING_LOW_HIGH
        )
        assert d.acousticWaterAlarmTrigger == WaterAlarmTrigger.NO_ALARM
        assert d.inAppWaterAlarmTrigger == WaterAlarmTrigger.MOISTURE_DETECTION
        assert d.sirenWaterAlarmTrigger == WaterAlarmTrigger.NO_ALARM
        d.id = "INVALID_ID"
        result = d.set_acoustic_alarm_timing(AcousticAlarmTiming.SIX_MINUTES)
        assert not result.success
        result = d.set_acoustic_alarm_signal(
            AcousticAlarmSignal.FREQUENCY_ALTERNATING_LOW_HIGH
        )
        assert not result.success
        result = d.set_inapp_water_alarm_trigger(WaterAlarmTrigger.MOISTURE_DETECTION)
        assert not result.success
        result = d.set_acoustic_water_alarm_trigger(WaterAlarmTrigger.NO_ALARM)
        assert not result.success
        result = d.set_siren_water_alarm_trigger(WaterAlarmTrigger.NO_ALARM)
        assert not result.success


def test_motion_detector_push_button(fake_home: Home):
    d = MotionDetectorPushButton(fake_home._connection)
    d = fake_home.search_device_by_id("3014F711000000000AAAAA25")
    assert isinstance(d, MotionDetectorPushButton)
    assert d.permanentFullRx is True
    assert d.illumination == 14.2
    assert d.currentIllumination is None
    assert d.motionBufferActive is True
    assert d.motionDetected is False
    assert d.motionDetectionSendInterval == MotionDetectionSendInterval.SECONDS_240
    assert d.numberOfBrightnessMeasurements == 7
    assert str(d) == (
        "HmIP-SMI55 Bewegungsmelder für 55er Rahmen – innen lowBat(False) unreach(False) rssiDeviceValue(-46) "
        "rssiPeerValue(None) configPending(False) dutyCycle(False) motionDetected(False) "
        "illumination(14.2) motionBufferActive(True) motionDetectionSendInterval(SECONDS_240) "
        "numberOfBrightnessMeasurements(7) currentIllumination(None) permanentFullRx(True)"
    )

    d = fake_home.search_device_by_id("3014F71100000000000SMI55")
    assert isinstance(d, WiredMotionDetectorPushButton)


def test_motion_detector(fake_home: Home):
    d = MotionDetectorIndoor(fake_home._connection)
    d = fake_home.search_device_by_id("3014F711000000000000BB11")
    assert d.illumination == 0.1
    assert d.currentIllumination is None
    assert d.motionBufferActive is False
    assert d.motionDetected is True
    assert d.motionDetectionSendInterval == MotionDetectionSendInterval.SECONDS_480
    assert d.numberOfBrightnessMeasurements == 7
    assert str(d) == (
        "HmIP-SMI Wohnzimmer lowBat(False) unreach(False) rssiDeviceValue(-56) rssiPeerValue(-52) configPending(False) "
        "dutyCycle(False) sabotage(False) motionDetected(True) illumination(0.1) motionBufferActive(False) "
        "motionDetectionSendInterval(SECONDS_480) numberOfBrightnessMeasurements(7)"
    )
    d = MotionDetectorOutdoor(fake_home._connection)
    d = fake_home.search_device_by_id("3014F71100000000000BBB17")
    assert d.illumination == 233.4
    assert d.currentIllumination is None
    assert d.motionBufferActive is True
    assert d.motionDetected is True
    assert d.motionDetectionSendInterval == MotionDetectionSendInterval.SECONDS_240
    assert d.numberOfBrightnessMeasurements == 7
    assert str(d) == (
        "HmIP-SMO-A Außen Küche lowBat(False) unreach(False) rssiDeviceValue(-70) rssiPeerValue(-67) configPending(False) "
        "dutyCycle(False) motionDetected(True) illumination(233.4) motionBufferActive(True) "
        "motionDetectionSendInterval(SECONDS_240) numberOfBrightnessMeasurements(7) currentIllumination(None)"
    )


def test_presence_detector_indoor(fake_home: Home):
    d = PresenceDetectorIndoor(fake_home._connection)
    d = fake_home.search_device_by_id("3014F711AAAAAAAAAAAAAA51")
    assert d.illumination == 1.8
    assert d.currentIllumination is None
    assert d.motionBufferActive is False
    assert d.presenceDetected is False
    assert d.motionDetectionSendInterval == MotionDetectionSendInterval.SECONDS_240
    assert d.numberOfBrightnessMeasurements == 7
    assert str(d) == (
        "HmIP-SPI SPI_1 lowBat(False) unreach(False) rssiDeviceValue(-62) rssiPeerValue(-61) configPending(False) "
        "dutyCycle(False) sabotage(False) presenceDetected(False) illumination(1.8) motionBufferActive(False) "
        "motionDetectionSendInterval(SECONDS_240) numberOfBrightnessMeasurements(7)"
    )


def test_push_button_6(fake_home: Home):
    d = PushButton6(fake_home._connection)
    d = fake_home.search_device_by_id("3014F711BBBBBBBBBBBBB017")
    assert d.modelId == 300
    assert d.label == "Wandtaster - 6-fach"


def test_push_button_6_led_switch(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000WRC6230")
        assert isinstance(d, PushButton6LedSwitch)
        assert d.modelId == 588
        assert d.modelType == "HmIP-WRC6-230"
        assert d.label == "Wandtaster - 6-fach LED"

        # Check SINGLE_KEY_CHANNEL (button 1)
        c = d.functionalChannels[1]
        assert isinstance(c, SingleKeyChannel)
        assert c.index == 1

        # Check MULTI_MODE_INPUT_CHANNEL (channel 7)
        c = d.functionalChannels[7]
        assert isinstance(c, MultiModeInputChannel)
        assert c.index == 7
        assert c.multiModeInputMode == MultiModeInputMode.SWITCH_BEHAVIOR

        # Check SWITCH_CHANNEL (channel 8)
        c = d.functionalChannels[8]
        assert isinstance(c, SwitchChannel)
        assert c.index == 8
        assert c.on == False

        # Check OPTICAL_SIGNAL_CHANNEL (channel 9)
        c = d.functionalChannels[9]
        assert isinstance(c, OpticalSignalChannel)
        assert c.index == 9
        assert c.dimLevel == 0.0
        assert c.on == False
        assert c.opticalSignalBehaviour == OpticalSignalBehaviour.ON
        assert c.simpleRGBColorState == RGBColorState.WHITE

        # Check OPTICAL_SIGNAL_GROUP_CHANNEL (channel 15)
        c = d.functionalChannels[15]
        assert isinstance(c, OpticalSignalGroupChannel)
        assert c.index == 15

        # Test optical signal control
        d.set_optical_signal(
            9, OpticalSignalBehaviour.BILLOW_MIDDLE, RGBColorState.BLUE
        )
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711000000000WRC6230")
        c = d.functionalChannels[9]
        assert c.dimLevel == 1.01
        assert c.opticalSignalBehaviour == OpticalSignalBehaviour.BILLOW_MIDDLE
        assert c.simpleRGBColorState == "BLUE"

        # Test dim level control
        d.set_dim_level(9, 0.5)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711000000000WRC6230")
        c = d.functionalChannels[9]
        assert c.dimLevel == 0.5


def test_push_button_flat(fake_home: Home):
    d = PushButtonFlat(fake_home._connection)
    d = fake_home.search_device_by_id("3014F711PUSH_BUTTON_FLAT")
    assert isinstance(d, PushButtonFlat)
    assert d.modelId == 431
    assert d.label == "Wandtaster"


def test_wired_push_button(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000000WWRC6")
        assert isinstance(d, WiredPushButton)

        c = d.functionalChannels[2]

        assert isinstance(c, OpticalSignalChannel)
        assert c.index == 10
        assert c.dimLevel == 0.0
        assert c.on == False
        assert c.opticalSignalBehaviour == OpticalSignalBehaviour.OFF
        assert c.simpleRGBColorState == RGBColorState.BLACK
        assert (
                str(c)
                == "OPTICAL_SIGNAL_CHANNEL unknown Index(10) dimLevel(0.0) on(False) opticalSignalBehaviour(OFF) powerUpSwitchState(PERMANENT_OFF) profileMode(None) simpleRGBColorState(BLACK) userDesiredProfileMode(AUTOMATIC)"
        )

        d.set_dim_level(10, 0.5)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F71100000000000WWRC6")
        c = d.functionalChannels[2]
        assert c.dimLevel == 0.5

        d.set_optical_signal(
            10, OpticalSignalBehaviour.BILLOW_MIDDLE, RGBColorState.BLUE
        )
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F71100000000000WWRC6")
        c = d.functionalChannels[2]
        assert c.dimLevel == 1.01
        assert c.opticalSignalBehaviour == OpticalSignalBehaviour.BILLOW_MIDDLE
        assert c.simpleRGBColorState == "BLUE"

        c = d.functionalChannels[5]
        assert isinstance(c, OpticalSignalGroupChannel)
        d.set_dim_level(13, 0.5)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F71100000000000WWRC6")
        c = d.functionalChannels[5]
        assert c.dimLevel == 0.5

        d.set_optical_signal(
            13, OpticalSignalBehaviour.BILLOW_MIDDLE, RGBColorState.BLUE
        )
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F71100000000000WWRC6")
        c = d.functionalChannels[5]
        assert c.dimLevel == 1.01
        assert c.opticalSignalBehaviour == OpticalSignalBehaviour.BILLOW_MIDDLE
        assert c.simpleRGBColorState == "BLUE"


def test_remote_control_8(fake_home: Home):
    d = PushButton6(fake_home._connection)
    d = fake_home.search_device_by_id("3014F711BBBBBBBBBBBBB016")
    assert d.modelId == 299
    assert d.label == "Fernbedienung - 8 Tasten"


def test_remote_control_compact(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000CRC")
    assert isinstance(d, RemoteControlCompact)
    assert d.modelType == "ELV-SH-CRC"
    assert d.modelId == 593
    assert d.permanentlyReachable is False

    key = d.functionalChannels[1]
    assert isinstance(key, SingleKeyChannel)
    assert key.channelRole == "KEY_OR_SWITCH_FOR_GROUP"
    assert key.doublePressTime == 0.0


def test_door_bell_button(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000DBB")
    assert isinstance(d, DoorBellButton)
    c = d.functionalChannels[1]
    assert isinstance(c, SingleKeyChannel)
    assert c.doorBellSensorEventTimestamp == 1675197541117
    assert c.doublePressTime == 0.0


def test_wall_mounted_remote_control_rotary_button(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711AAAAAAAAAAAAA001")
    assert isinstance(d, WallMountedRemoteControlRotaryButton)
    assert d.modelType == "HmIP-WRCR"
    assert d.modelId == 416

    push = d.functionalChannels[1]
    assert isinstance(push, SingleKeyChannel)
    assert push.index == 1

    cw = d.functionalChannels[2]
    assert isinstance(cw, RotaryWheelChannel)
    assert cw.rotationDirection == "CLOCK_WISE"

    ccw = d.functionalChannels[3]
    assert isinstance(ccw, RotaryWheelChannel)
    assert ccw.rotationDirection == "COUNTER_CLOCK_WISE"


def test_key_remote_control_key_matic(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711AAAAAAAAAAAAA002")
    assert isinstance(d, KeyRemoteControlKeyMatic)
    assert d.modelType == "HmIP-KRC-K"

    for idx in range(1, 5):
        ch = d.functionalChannels[idx]
        assert isinstance(ch, SingleKeyChannel)
        assert ch.index == idx
        assert ch.channelRole == "KEY_GROUP_FOR_DOOR_LOCK"


def test_open_collector_8(fake_home: Home):
    with no_ssl_verification():
        d = OpenCollector8Module(fake_home._connection)
        d = fake_home.search_device_by_id("3014F711BBBBBBBBBBBBB18")
        c = d.functionalChannels[2]
        assert isinstance(c, SwitchChannel)
        assert c.index == 2
        assert c.on is False
        assert c.profileMode == "AUTOMATIC"
        c = d.functionalChannels[8]
        assert isinstance(c, SwitchChannel)
        assert c.index == 8
        assert c.on is True
        assert c.profileMode == "AUTOMATIC"
        d.turn_off(8)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711BBBBBBBBBBBBB18")
        c = d.functionalChannels[8]
        assert c.on is False


def test_passage_detector(fake_home: Home):
    with no_ssl_verification():
        d = PassageDetector(fake_home._connection)
        d = fake_home.search_device_by_id("3014F7110000000000000054")
        assert d.leftCounter == 966
        assert d.leftRightCounterDelta == 164
        assert d.passageBlindtime == 1.5
        assert d.passageDirection == PassageDirection.LEFT
        assert d.passageSensorSensitivity == 50.0
        assert d.passageTimeout == 0.5
        assert d.rightCounter == 802
        assert str(d) == (
            "HmIP-SPDR SPDR_1 lowBat(False) unreach(False) rssiDeviceValue(-76) rssiPeerValue(None) configPending(False) dutyCycle(False)"
            " sabotage(False) leftCounter(966) leftRightCounterDelta(164) passageBlindtime(1.5) passageDirection(LEFT) passageSensorSensitivity(50.0)"
            " passageTimeout(0.5) rightCounter(802)"
        )


def test_full_flush_shutter(fake_home: Home):
    with no_ssl_verification():
        d = FullFlushShutter(fake_home._connection)
        d = fake_home.search_device_by_id("3014F711ACBCDABCADCA66")
        assert d.bottomToTopReferenceTime == 30.080000000000002
        assert d.changeOverDelay == 0.5
        assert d.delayCompensationValue == 12.7
        assert d.endpositionAutoDetectionEnabled is True
        assert d.previousShutterLevel is None
        assert d.processing is False
        assert d.profileMode == "AUTOMATIC"
        assert d.selfCalibrationInProgress is None
        assert d.shutterLevel == 1.0
        assert d.supportingDelayCompensation is True
        assert d.supportingEndpositionAutoDetection is True
        assert d.supportingSelfCalibration is True
        assert d.topToBottomReferenceTime == 24.68
        assert d.userDesiredProfileMode == "AUTOMATIC"
        assert str(d) == (
            "HmIP-BROLL BROLL_1 lowBat(None) unreach(False) rssiDeviceValue(-78) rssiPeerValue(-77) configPending(False)"
            " dutyCycle(False) shutterLevel(1.0) topToBottom(24.68) bottomToTop(30.080000000000002)"
        )
        d.set_shutter_level(0.4)
        d.set_shutter_stop()  # this will not do anything in the test run
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711ACBCDABCADCA66")
        assert d.shutterLevel == 0.4


def test_full_flush_blind(fake_home: Home):
    with no_ssl_verification():
        d = FullFlushBlind(fake_home._connection)
        d = fake_home.search_device_by_id("3014F711BADCAFE000000001")
        assert d.shutterLevel == 1.0
        assert d.slatsLevel == 1.0
        assert d.blindModeActive is True
        assert d.slatsReferenceTime == 2.0
        d.set_slats_level(0.4)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711BADCAFE000000001")
        assert d.shutterLevel == 1.0
        assert d.slatsLevel == 0.4
        d.set_slats_level(0.8, 0.3)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711BADCAFE000000001")
        assert d.shutterLevel == 0.3
        assert d.slatsLevel == 0.8
        assert str(d) == (
            "HmIP-FBL Sofa links lowBat(None) unreach(False) rssiDeviceValue(-73) "
            "rssiPeerValue(-78) configPending(False) dutyCycle(False) "
            "shutterLevel(0.3) topToBottom(41.0) bottomToTop(41.0) "
            "slatsLevel(0.8) blindModeActive(True)"
        )


def test_brand_blind(fake_home: Home):
    with no_ssl_verification():
        d = BrandBlind(fake_home._connection)
        d = fake_home.search_device_by_id("3014F71100000000000BBL24")
        assert isinstance(d, BrandBlind)
        assert str(d) == (
            "HmIP-BBL Jalousie Schiebetür lowBat(None) unreach(False) "
            "rssiDeviceValue(-64) rssiPeerValue(-76) configPending(False) "
            "dutyCycle(False) shutterLevel(0.885) topToBottom(53.68) bottomToTop(54.88) "
            "slatsLevel(1.0) blindModeActive(True)"
        )


def test_alarm_siren_indoor(fake_home: Home):
    with no_ssl_verification():
        d = AlarmSirenIndoor(fake_home._connection)
        d = fake_home.search_device_by_id("3014F7110000000000BBBBB8")
        assert str(d) == (
            "HmIP-ASIR Alarmsirene lowBat(False) unreach(False) rssiDeviceValue(-59) "
            "rssiPeerValue(None) configPending(False) dutyCycle(False) sabotage(False)"
        )


def test_alarm_siren_outdoor(fake_home: Home):
    with no_ssl_verification():
        d = AlarmSirenIndoor(fake_home._connection)
        d = fake_home.search_device_by_id("3014F7110000ABCDABCD0033")
        assert str(d) == (
            "HmIP-ASIR-O Alarmsirene – außen lowBat(False) unreach(False) rssiDeviceValue(-51) "
            "rssiPeerValue(None) configPending(False) dutyCycle(False) sabotage(False) badBatteryHealth(True)"
        )


def test_floor_terminal_block(fake_home: Home):
    with no_ssl_verification():
        d = FloorTerminalBlock6(fake_home._connection)
        d = fake_home.search_device_by_id("3014F7110000000000BBBBB1")
        assert d.frostProtectionTemperature == 8.0
        assert d.coolingEmergencyValue == 0.0
        assert d.globalPumpControl is True
        assert d.heatingEmergencyValue == 0.25
        assert d.heatingLoadType == HeatingLoadType.LOAD_BALANCING
        assert d.heatingValveType == HeatingValveType.NORMALLY_CLOSE
        assert d.valveProtectionDuration == 5
        assert d.valveProtectionSwitchingInterval == 14
        assert d.pumpFollowUpTime == 2
        assert d.pumpLeadTime == 2
        assert d.pumpProtectionDuration == 1
        assert d.pumpProtectionSwitchingInterval == 14
        assert d.functionalChannels[1].valvePosition == 0.0
        assert d.functionalChannels[2].valvePosition == 1.0
        assert str(d) == (
            "HmIP-FAL230-C6 Fußbodenheizungsaktor lowBat(None) unreach(False) "
            "rssiDeviceValue(-62) rssiPeerValue(None) configPending(False) dutyCycle(False) "
            "globalPumpControl(True) heatingValveType(NORMALLY_CLOSE) heatingLoadType(LOAD_BALANCING) "
            "coolingEmergencyValue(0.0) frostProtectionTemperature(8.0) "
            "heatingEmergencyValue(0.25) valveProtectionDuration(5) valveProtectionSwitchingInterval(14) "
            "pumpFollowUpTime(2) pumpLeadTime(2) "
            "pumpProtectionDuration(1) pumpProtectionSwitchingInterval(14)"
        )
        d = FloorTerminalBlock10(fake_home._connection)
        d = fake_home.search_device_by_id("3014F71100000000FAL24C10")
        assert d.functionalChannels[2].valvePosition is None
        assert str(d) == (
            "HmIP-FAL24-C10 Fußbodenheizungsaktor lowBat(None) unreach(False) "
            "rssiDeviceValue(-73) rssiPeerValue(-74) configPending(False) "
            "dutyCycle(False) globalPumpControl(True) heatingValveType(NORMALLY_CLOSE) "
            "heatingLoadType(LOAD_BALANCING) coolingEmergencyValue(0.0) "
            "frostProtectionTemperature(8.0) heatingEmergencyValue(0.25) "
            "valveProtectionDuration(5) valveProtectionSwitchingInterval(14) "
            "pumpFollowUpTime(2) pumpLeadTime(2) pumpProtectionDuration(1) "
            "pumpProtectionSwitchingInterval(14)"
        )
        d = FloorTerminalBlock12(fake_home._connection)
        d = fake_home.search_device_by_id("3014F7110000000000000049")
        assert d.minimumFloorHeatingValvePosition == 0.0
        d.set_minimum_floor_heating_valve_position(0.2)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000049")
        assert d.minimumFloorHeatingValvePosition == 0.2
        assert str(d) == (
            "HmIP-FALMOT-C12 Fußbodenheizungsaktor OG motorisch lowBat(None) unreach(False) "
            "rssiDeviceValue(-55) rssiPeerValue(None) configPending(False) dutyCycle(False) "
            "minimumFloorHeatingValvePosition(0.2) "
            "pulseWidthModulationAtLowFloorHeatingValvePositionEnabled(True) coolingEmergencyValue(0.0) "
            "frostProtectionTemperature(8.0) heatingEmergencyValue(0.25) "
            "valveProtectionDuration(5) valveProtectionSwitchingInterval(14)"
        )

        d = FloorTerminalBlock12(fake_home._connection)
        d = fake_home.search_device_by_id("3014F7110000000000FALMOT")
        assert d.minimumFloorHeatingValvePosition == 0.0
        d.set_minimum_floor_heating_valve_position(0.2)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000FALMOT")
        assert d.minimumFloorHeatingValvePosition == 0.2
        assert str(d) == (
            "HmIP-FALMOT-C12 Fussbodenheizungsaktor lowBat(None) unreach(False) "
            "rssiDeviceValue(-62) rssiPeerValue(None) configPending(False) dutyCycle(False) "
            "minimumFloorHeatingValvePosition(0.2) "
            "pulseWidthModulationAtLowFloorHeatingValvePositionEnabled(False) coolingEmergencyValue(0.0) "
            "frostProtectionTemperature(5.0) heatingEmergencyValue(0.25) "
            "valveProtectionDuration(5) valveProtectionSwitchingInterval(14)"
        )

        c = d.functionalChannels[1]
        assert isinstance(c, FloorTerminalBlockMechanicChannel)
        assert c.valveState == ValveState.ADAPTION_DONE
        assert c.valvePosition == 0.5
        assert c.label == "Kanal 1"
        assert c.dewPointAlarmActive is False
        assert c.emergencyOperationActive is False
        assert c.externalClockActive is False
        assert c.frostProtectionActive is False
        assert c.humidityLimiterAlarm is False
        assert c.humidityLimiterPreAlarm is False

        d = WiredFloorTerminalBlock12(fake_home._connection)
        d = fake_home.search_device_by_id("3014F7110000000000000053")
        assert d.minimumFloorHeatingValvePosition == 0.0
        d.set_minimum_floor_heating_valve_position(0.2)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000000000053")
        assert d.minimumFloorHeatingValvePosition == 0.2
        assert str(d) == (
            "HmIPW-FALMOT-C12 Wired Fußbodenheizungsaktor – 12-fach, motorisch lowBat(None) unreach(False) "
            "rssiDeviceValue(None) rssiPeerValue(None) configPending(False) dutyCycle(None) "
            "minimumFloorHeatingValvePosition(0.2) "
            "pulseWidthModulationAtLowFloorHeatingValvePositionEnabled(False) coolingEmergencyValue(0.0) "
            "frostProtectionTemperature(8.0) heatingEmergencyValue(0.0) "
            "valveProtectionDuration(5) valveProtectionSwitchingInterval(14)"
        )


def test_key_remote_control(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711ABCDEF0000000014")
        assert isinstance(d, KeyRemoteControl4)


def test_brand_switch2(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000075")
        assert isinstance(d, BrandSwitch2)

        d.turn_on(1)
        fake_home.get_current_state()
        assert d.functionalChannels[1].on == True
        d.turn_off(1)
        fake_home.get_current_state()
        assert d.functionalChannels[1].on == False

        d.turn_on(2)
        fake_home.get_current_state()
        assert d.functionalChannels[2].on == True
        d.turn_off(2)
        fake_home.get_current_state()
        assert d.functionalChannels[2].on == False


def test_brand_switch_notification_light(fake_home: Home):
    with no_ssl_verification():
        d = BrandSwitchNotificationLight(fake_home._connection)
        d = fake_home.search_device_by_id("3014F711BSL0000000000050")
        c = d.functionalChannels[d.topLightChannelIndex]
        assert isinstance(c, NotificationLightChannel)
        assert c.simpleRGBColorState == RGBColorState.RED
        assert c.dimLevel == 0.0
        c = d.functionalChannels[d.bottomLightChannelIndex]
        assert isinstance(c, NotificationLightChannel)
        assert c.simpleRGBColorState == RGBColorState.GREEN
        assert c.dimLevel == 1.0
        d.set_rgb_dim_level(d.topLightChannelIndex, RGBColorState.BLUE, 0.5)
        d.set_rgb_dim_level_with_time(
            d.bottomLightChannelIndex, RGBColorState.YELLOW, 0.7, 10, 20
        )
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F711BSL0000000000050")
        c = d.functionalChannels[d.topLightChannelIndex]
        assert isinstance(c, NotificationLightChannel)
        assert c.simpleRGBColorState == RGBColorState.BLUE
        assert c.dimLevel == 0.5
        c = d.functionalChannels[d.bottomLightChannelIndex]
        assert isinstance(c, NotificationLightChannel)
        assert c.simpleRGBColorState == RGBColorState.YELLOW
        assert c.dimLevel == 0.7
        assert str(d) == (
            "HmIP-BSL Treppe lowBat(None) unreach(False) "
            "rssiDeviceValue(-67) rssiPeerValue(-70) configPending(False) "
            "dutyCycle(False) on(True) profileMode(AUTOMATIC) "
            "userDesiredProfileMode(AUTOMATIC) topDimLevel(0.5) "
            "topColor(BLUE) bottomDimLevel(0.7) bottomColor(YELLOW)"
        )


def test_light_sensor(fake_home: Home):
    with no_ssl_verification():
        d = LightSensor(fake_home._connection)
        d = fake_home.search_device_by_id("3014F711SLO0000000000026")
        assert d.averageIllumination == 807.3
        assert d.currentIllumination == 785.2
        assert d.highestIllumination == 837.1
        assert d.lowestIllumination == 785.2
        assert str(d) == (
            "HmIP-SLO Lichtsensor Nord lowBat(False) unreach(False) rssiDeviceValue(-60) "
            "rssiPeerValue(None) configPending(False) dutyCycle(False) "
            "averageIllumination(807.3) currentIllumination(785.2) "
            "highestIllumination(837.1) lowestIllumination(785.2)"
        )


def test_door_sensor_tm(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F0000000000000FAF9B4")
        assert d.doorState == DoorState.CLOSED
        assert d.on is False
        assert d.processing is False
        assert d.ventilationPositionSupported is True
        assert str(d) == (
            "HmIP-MOD-TM Garage Door Module lowBat(None) unreach(False) rssiDeviceValue(-52) "
            "rssiPeerValue(-54) configPending(False) dutyCycle(False) doorState(CLOSED) "
            "on(False) processing(False) ventilationPositionSupported(True)"
        )
        d.send_door_command(doorCommand=DoorCommand.OPEN)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F0000000000000FAF9B4")
        assert d.doorState == DoorState.OPEN


def test_door_bell_contact_interface(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000DSDPCB")
    assert isinstance(d, DoorBellContactInterface)
    c = d.functionalChannels[1]
    assert isinstance(c, MultiModeInputChannel)
    assert c.doorBellSensorEventTimestamp == 1673006015756
    assert c.corrosionPreventionActive == False
    assert c.channelRole == "DOOR_BELL_INPUT"


def test_hoermann_drives_module(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000HOERMANN")
        assert d.doorState == DoorState.CLOSED
        assert d.on is False
        assert d.processing is False
        assert d.ventilationPositionSupported is True
        assert str(d) == (
            "HmIP-MOD-HO Garage door lowBat(None) unreach(False) rssiDeviceValue(-71) "
            "rssiPeerValue(-76) configPending(False) dutyCycle(False) doorState(CLOSED) "
            "on(False) processing(False) ventilationPositionSupported(True)"
        )
        d.send_door_command(doorCommand=DoorCommand.CLOSE)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F7110000000HOERMANN")
        assert d.doorState == DoorState.CLOSED


def test_pluggable_mains_failure(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000ABCD50")
        assert d.powerMainsFailure is False
        assert d.genericAlarmSignal is AlarmSignalType.FULL_ALARM
        assert str(d) == (
            "HmIP-PMFS Netzausfallüberwachung lowBat(None) unreach(False) rssiDeviceValue(-58) "
            "rssiPeerValue(None) configPending(False) dutyCycle(False) powerMainsFailure(False) "
            "genericAlarmSignal(FULL_ALARM)"
        )


def test_wall_thermostat_basic(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000AAA5")
        assert d.display == ClimateControlDisplay.ACTUAL
        assert d.humidity == 42
        assert str(d) == (
            "HmIP-WTH-B Thermostat Schlafen Tal lowBat(False) unreach(False) rssiDeviceValue(-58) "
            "rssiPeerValue(-59) configPending(False) dutyCycle(False) operationLockActive(False) "
            "actualTemperature(16.0) humidity(42) vaporAmount(5.710127947243264) "
            "setPointTemperature(12.0)"
        )


def test_home_control_access_point(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711A000000BAD0C0DED")
        assert str(d) == (
            "HmIP-HAP HOME_CONTROL_ACCESS_POINT lowBat(None) unreach(False) rssiDeviceValue(None) "
            "rssiPeerValue(None) configPending(False) dutyCycle(False) dutyCycleLevel(8.0) "
            "accessPointPriority(1) signalBrightness(1.0)"
        )


def test_home_control_access_point_two(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000HAP2")
        assert isinstance(d, HomeControlAccessPoint)
        assert isinstance(d.functionalChannels[0], AccessControllerChannel)
        assert d.dutyCycleLevel == 5
        assert d.signalBrightness == 0.25
        # The HAP2 omits accessPointPriority entirely: the attribute keeps its
        # default and stays out of __str__, since set_attr_from_dict skips
        # missing keys.
        assert d.accessPointPriority == 0
        assert "accessPointPriority" not in str(d)
        assert str(d) == (
            "HmIP-HAP2-A HOME_CONTROL_ACCESS_POINT_TWO lowBat(None) unreach(False) "
            "rssiDeviceValue(None) rssiPeerValue(None) configPending(False) dutyCycle(False) "
            "filteredMulticastRoutingEnabled(True) dutyCycleLevel(5) signalBrightness(0.25)"
        )


def test_wired_din_rail_access_point(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000000WDRAP")
        c = d.functionalChannels[0]
        assert isinstance(c, AccessControllerWiredChannel)
        assert isinstance(d, WiredDinRailAccessPoint)


def test_blind_module(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100BLIND_MODULE00")
        assert str(d) == (
            "HmIP-HDM1 Sonnenschutz Balkontür lowBat(False) unreach(False) rssiDeviceValue(-85) "
            "rssiPeerValue(-78) configPending(False) dutyCycle(False) automationDriveSpeed(SLOW_SPEED) "
            "manualDriveSpeed(NOMINAL_SPEED) favoritePrimaryShadingPosition(0.5) "
            "favoriteSecondaryShadingPosition(0.5) primaryCloseAdjustable(True) "
            "primaryOpenAdjustable(True) primaryShadingStateType(POSITION_USED) "
            "secondaryCloseAdjustable(False) secondaryOpenAdjustable(False) "
            "secondaryShadingStateType(NOT_EXISTENT) primaryShadingLevel(0.94956) "
            "secondaryShadingLevel(0) previousPrimaryShadingLevel(None) "
            "previousSecondaryShadingLevel(None) identifyOemSupported(True) productId(10) "
            "profileMode(AUTOMATIC) userDesiredProfileMode(AUTOMATIC) shadingDriveVersion(None) "
            "shadingPackagePosition(TOP) shadingPositionAdjustmentActive(None) "
            "shadingPositionAdjustmentClientId(None)"
        )

        d.set_primary_shading_level(5)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F71100BLIND_MODULE00")
        assert d.primaryShadingLevel == 5

        d.set_secondary_shading_level(0.5, 1.0)
        fake_home.get_current_state()
        d = fake_home.search_device_by_id("3014F71100BLIND_MODULE00")
        assert d.primaryShadingLevel == 0.5
        assert d.secondaryShadingLevel == 1.0


def test_rain_sensor(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000RAIN_SENSOR")

        assert d.raining == True
        assert d.rainSensorSensitivity == 50.0

        assert str(d) == (
            "HmIP-SRD Regensensor lowBat(None) unreach(False) rssiDeviceValue(-91) "
            "rssiPeerValue(None) configPending(False) dutyCycle(False) "
            "rainSensorSensitivity(50.0) raining(True)"
        )


def test_din_rail_switch(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110DIN_RAIL_SWITCH")
    assert isinstance(d, FullFlushInputSwitch)
    assert d.binaryBehaviorType == BinaryBehaviorType.NORMALLY_CLOSE
    assert d.on == None
    assert d.multiModeInputMode == MultiModeInputMode.KEY_BEHAVIOR
    assert d.profileMode == None
    assert d.userDesiredProfileMode == ProfileMode.AUTOMATIC
    assert str(d) == (
        "HmIP-DRSI1 Schaltaktor für Hutschienenmontage – 1-fach lowBat(None) unreach(None) "
        "rssiDeviceValue(None) rssiPeerValue(None) configPending(None) dutyCycle(None) "
        "deviceOverheated(False) devicePowerFailureDetected(False) "
        "binaryBehaviorType(NORMALLY_CLOSE) multiModeInputMode(KEY_BEHAVIOR) on(None) "
        "profileMode(None) userDesiredProfileMode(AUTOMATIC) on(None) profileMode(None) "
        "userDesiredProfileMode(AUTOMATIC)"
    )


def test_din_rail_dimmer_3(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711A000DIN_RAIL_DIMMER3")
    assert isinstance(d, DinRailDimmer3)
    assert d.dimLevel == d.c1dimLevel
    assert d.c1dimLevel == 0.1
    assert d.c2dimLevel == 0.2
    assert d.c3dimLevel == 0.3


def test_temperatur_sensor_2_delta(fake_home: Home):
    d = fake_home.search_device_by_id("3014F711000HmIP-STE2-PCB")
    assert isinstance(d, TemperatureDifferenceSensor2)
    assert d.temperatureExternalDelta == -0.3
    assert d.temperatureExternalOne == 37.8
    assert d.temperatureExternalTwo == 38.1

    assert str(d) == (
        "HmIP-STE2-PCB Temperatursensor Speicher lowBat(False) unreach(False) "
        "rssiDeviceValue(-61) rssiPeerValue(None) configPending(False) dutyCycle(False) "
        "temperatureExternalDelta(-0.3) temperatureExternalOne(37.8) temperatureExternalTwo(38.1)"
    )


def test_temperatur_sensor_2_delta_2(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000300015")
    assert isinstance(d, TemperatureDifferenceSensor2)
    assert d.temperatureExternalDelta == -0.1
    assert d.temperatureExternalOne == 22.4
    assert d.temperatureExternalTwo == 22.5

    assert str(d) == (
        "HmIP-STE2-PCB Temperatursensor mit externen F\u00fchlern \u2013 2-fach lowBat(False) unreach(False) "
        "rssiDeviceValue(-60) rssiPeerValue(None) configPending(False) dutyCycle(False) "
        "temperatureExternalDelta(-0.1) temperatureExternalOne(22.4) temperatureExternalTwo(22.5)"
    )


def test_temperatur_sensor_2_delta_platin(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000ELVPTI2")
    assert isinstance(d, TemperatureDifferenceSensor2)
    assert d.temperatureExternalDelta == -1.5
    assert d.temperatureExternalOne == 29.6
    assert d.temperatureExternalTwo == 31.1


def test_wall_mounted_garage_door_controller(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000WGC")
        assert isinstance(d, WallMountedGarageDoorController)
        assert d.impulseDuration == 0.10000000149011612
        assert d.processing == False

        d.send_start_impulse()

        assert str(d) == (
            "HmIP-WGC Garagentortaster lowBat(False) unreach(False) "
            "rssiDeviceValue(-30) rssiPeerValue(-34) configPending(False) dutyCycle(False) deviceUndervoltage(False) "
            "impulseDuration(0.10000000149011612) processing(False)"
        )


def test_door_lock_drive(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000DLD")
        assert isinstance(d, DoorLockDrive)
        assert d.lockState == LockState.LOCKED
        assert d.motorState == MotorState.STOPPED
        assert d.door_lock_channel == 1

        d.set_lock_state(LockState.OPEN)


def test_door_lock_drive2(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000DLD2")
        assert isinstance(d, DoorLockDrive)
        assert d.lockState == LockState.UNLOCKED
        assert d.motorState == MotorState.STOPPED
        assert d.door_lock_channel == 1

        d.set_lock_state(LockState.OPEN)


def test_door_lock_drive3(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000DLD3")
        assert isinstance(d, DoorLockDrive)
        assert d.lockState == LockState.LOCKED
        assert d.motorState == MotorState.STOPPED
        assert d.door_lock_channel == 1

        d.set_lock_state(LockState.OPEN)


def test_door_lock_drive_pro(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000DLP")
        assert isinstance(d, DoorLockDrivePro)
        assert d.lockState == LockState.UNLOCKED
        assert d.motorState == MotorState.STOPPED
        assert d.door_lock_channel == 1
        assert d.autoRelockEnabled is False
        assert d.doorOpeningDirection == "INWARDS"
        assert d.lockSilenceMode == "OFF"
        assert d.lockStateChangeReason == "MOTOR"
        assert d.autoRelockDelay == 300.0
        assert d.doorHandleType == "LEVER_HANDLE"
        assert d.doorLockDirection == "RIGHT"
        assert d.doorLockNeutralPosition == "VERTICAL"
        assert d.doorLockTurns == 2

        d.set_lock_state(LockState.OPEN)


def test_door_lock_sensor(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000DLS")
        assert isinstance(d, DoorLockSensor)
        assert d.doorLockDirection == "LEFT"
        assert d.doorLockNeutralPosition == "HORIZONTAL"
        assert d.doorLockTurns == 2
        assert d.lockState == None


def test_wired_din_rail_switch4(fake_home: Home):
    # with no_ssl_verification():
    d = fake_home.search_device_by_id("3014F711000WIREDSWITCH4")
    assert isinstance(d, WiredSwitch4)

    for i in range(1, 4):
        d.turn_on(i)
        fake_home.get_current_state()
        assert d.functionalChannels[i].on == True
        d.turn_off(i)
        fake_home.get_current_state()
        assert d.functionalChannels[i].on == False


def test_wired_input_switch_6(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000FIO6")
        assert isinstance(d, WiredInputSwitch6)


def test_wired_din_rail_blind(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000000DRBL4")
        assert isinstance(d, WiredDinRailBlind4)


def test_wired_presence_detector(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000WSPI")
        assert isinstance(d, PresenceDetectorIndoor)


def test_carbon_dioxide_sensor(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000SCTH230")
        assert isinstance(d, CarbonDioxideSensor)
        c = d.functionalChannels[1]
        assert c.actualTemperature == 25.5
        assert c.carbonDioxideConcentration == 1181.0
        assert c.carbonDioxideVisualisationEnabled == True
        assert c.humidity == 37
        assert c.vaporAmount == 8.739326558877478


def test_rgbw_dimmer(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000RGBW")
        assert d is not None
        assert isinstance(d, RgbwDimmer)


def test_light_strip_dimmer(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000LSC")
        assert d is not None
        assert isinstance(d, RgbwDimmer)
        assert d.label == "Light Strip Controller"
        assert d.modelType == "HmIP-LSC"
        assert d.fastColorChangeSupported is True


def test_wall_mounted_thermostat_with_carbon(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000WGTC")
        assert isinstance(d, WallMountedThermostatWithCarbon)
        assert d.label == "Wandthermostat mit CO2"
        assert d.modelType == "HmIP-WGTC"
        assert d.carbonDioxideConcentration == 440.0
        assert d.actualTemperature == 22.6
        assert d.humidity == 48
        assert d.setPointTemperature == 18.0
        assert d.vaporAmount == 9.619851889906071
        assert d.temperatureOffset == -0.5
        assert d.display == ClimateControlDisplay.ACTUAL
        assert d.operationLockActive is False


def test_wired_carbon_temperature_humidity_sensor_display(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000000SCTHD")
        assert isinstance(d, WiredCarbonTemperatureHumiditySensorDisplay)
        assert d.label == "CO2 Sensor Wohnen"


def test_switch_measuring_cable_outdoor(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000000PSMCO")
        assert isinstance(d, SwitchMeasuring)
        assert d.label == "Schalt-Mess-Kabel"
        assert d.measuredAttributes == {"1": {"currentPowerConsumption": True}}


def test_usb_switch_measuring(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000USBSM")
        assert isinstance(d, SwitchMeasuring)
        assert d.label == "USB Switch Measuring"
        assert d.modelType == "HmIP-USBSM"


def test_switch_power_supply(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000ELVSPS25")
        assert isinstance(d, PlugableSwitch)
        assert d.on is False
        assert d.profileMode == "AUTOMATIC"
        assert d.userDesiredProfileMode == "AUTOMATIC"


def test_motion_detector_switch_outdoor(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000SMO230A")
        assert isinstance(d, MotionDetectorSwitchOutdoor)
        assert d.sabotage is False
        assert d.motionDetected is False
        assert d.illumination == 3158.0
        assert d.currentIllumination is None
        assert d.motionBufferActive is True
        assert d.motionDetectionSendInterval == MotionDetectionSendInterval.SECONDS_30
        assert d.numberOfBrightnessMeasurements == 3
        assert d.on is False
        assert d.profileMode == "AUTOMATIC"
        assert d.userDesiredProfileMode == "AUTOMATIC"
        assert "motionDetected(False)" in str(d)
        assert "illumination(3158.0)" in str(d)
        assert "on(False)" in str(d)
        assert "sabotage(False)" in str(d)

        motion_channel = d.get_functional_channel(FunctionalChannelType.MOTION_DETECTION_CHANNEL)
        switch_channel = d.get_functional_channel(FunctionalChannelType.SWITCH_CHANNEL)
        sabotage_channel = d.get_functional_channel(FunctionalChannelType.DEVICE_SABOTAGE)

        assert isinstance(motion_channel, MotionDetectionChannel)
        assert isinstance(switch_channel, SwitchChannel)
        assert isinstance(sabotage_channel, DeviceSabotageChannel)

        assert motion_channel.motionDetected is False
        assert motion_channel.illumination == 3158.0
        assert motion_channel.motionBufferActive is True
        assert motion_channel.motionDetectionSendInterval == MotionDetectionSendInterval.SECONDS_30
        assert motion_channel.numberOfBrightnessMeasurements == 3
        assert switch_channel.on is False
        assert switch_channel.profileMode == "AUTOMATIC"
        assert switch_channel.userDesiredProfileMode == "AUTOMATIC"
        assert sabotage_channel.sabotage is False


def test_wall_mounted_glass_switch(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000WGS")
        assert isinstance(d, WallMountedGlassSwitch)
        assert d.modelType == "HmIP-WGS"

        key_channels = [
            c
            for c in d.functionalChannels
            if c.functionalChannelType == "SINGLE_KEY_CHANNEL"
        ]
        assert [c.index for c in key_channels] == [4, 5, 6, 7]

        assert d.functionalChannels[2].dimLevel == 0.75
        assert d.functionalChannels[3].on is False
        assert d.inputLayoutMode == "FOUR_BUTTONS"


def test_dali_gateway(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711000000000000DALI")
        assert isinstance(d, DaliGateway)
        assert d.modelType == "HmIP-DRG-DALI"
        assert d.daliBusState == "BUS_OK"


def test_wall_mounted_universal_actuator(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000WUA")
        assert isinstance(d, WallMountedUniversalActuator)
        assert d.modelType == "HmIP-WUA"
        assert d.modelId == 442
        assert d.permanentlyReachable is True

        actuator = d.functionalChannels[1]
        assert isinstance(actuator, UniversalActuatorChannel)
        assert actuator.channelRole == "VENTILATION_ACTUATOR"
        assert actuator.on is True
        assert actuator.dimLevel == 0.01
        assert actuator.ventilationLevel == 0.01
        assert actuator.ventilationState == "VENTILATION"
        assert actuator.relayMode == "RELAY_OFFDELAY_0S"
        assert actuator.profileMode == "AUTOMATIC"


def test_wall_mounted_keypad(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000WKP")
        assert isinstance(d, WallMountedKeyPad)


def test_watering_actuator(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000000SHWSM")
        assert isinstance(d, WateringActuator)


def test_water_supply_stop(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000WSS")
        assert isinstance(d, WaterSupplyStop)
        assert d.modelType == "HmIP-WSS-GB"
        assert d.modelId == 609
        assert d.permanentlyReachable is True

        ch = d.functionalChannels[1]
        assert isinstance(ch, WaterSupplyStopChannel)
        assert ch.channelRole == "WATER_SUPPLY"
        assert ch.canbusSensorUsages == ["WATER_FLOW"]
        assert ch.waterSupplyState == WaterSupplyState.FULL_OPENED
        assert ch.waterFlow == 0
        assert ch.waterPressure is None
        assert ch.waterAlarmActive is False
        assert ch.waterAlarmGroupId == "00000000-0000-0000-0000-0000000000WA"
        assert ch.waterFlowThresholdExceeded is True
        assert ch.waterFlowDurationExceeded is False
        assert ch.waterFlowErrorThreshold == 37
        assert ch.waterFlowErrorThresholdAction == "NOTIFICATION_AND_CLOSE_VALVE"
        assert ch.waterFlowErrorDuration == 60
        assert ch.waterFlowErrorDurationAction == "NOTIFICATION_AND_CLOSE_VALVE"
        assert ch.waterSupplyVacationModeActive is False
        assert ch.vacationStartTime is None
        assert ch.vacationEndTime is None
        assert ch.externalSensorMode == "INACTIVE"
        assert ch.flushReminderInterval == 0
        assert ch.lastFlushTimestamp == 1785676204873
        assert ch.lastFlushReminderTimestamp == 1785676204873
        assert ch.processing is False


def test_soil_moisture_sensor_interface(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000ELVSHSMSI")
        assert isinstance(d, SoilMoistureSensorInterface)


def test_combination_signalling_device(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F711COMBINATION_SIGNALLING")
        assert isinstance(d, CombinationSignallingDevice)
        assert d.label == "Kombisignalmelder"
        assert d.modelType == "HmIP-MP3P"
        assert d.dimLevel == 0.0
        assert d.mp3ErrorState == "NO_ERROR"
        assert d.noSoundLowBat == False
        assert d.on == False
        assert d.playingFileActive == False
        assert d.profileMode == "AUTOMATIC"
        assert d.simpleRGBColorState == "BLACK"
        assert d.soundFile == "INTERNAL_SOUNDFILE"
        assert "SECURITY_ALARM" in d.lightSoundNotificationSettings
        assert "SMOKE_ALARM" in d.lightSoundNotificationSettings
        assert d.lightSoundNotificationSettings["SECURITY_ALARM"]["simpleRGBColor"] == "RED"
        assert d.lightSoundNotificationSettings["SECURITY_ALARM"]["volumeLevel"] == 0.9


def test_status_board_8(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F71100000000ELVSHSB8")
        assert isinstance(d, StatusBoard8)
        assert d.label == "Status Board 8"
        assert d.modelType == "ELV-SH-SB8"

        # Test first LED channel
        c = d.functionalChannels[1]
        assert isinstance(c, SwitchChannel)
        assert c.index == 1
        assert c.on is False
        assert c.profileMode == "AUTOMATIC"

        # Test last LED channel
        c = d.functionalChannels[8]
        assert isinstance(c, SwitchChannel)
        assert c.index == 8
        assert c.on is False
        assert c.profileMode == "AUTOMATIC"

        # Verify all 8 LED channels exist (channels 1-8)
        assert len(d.functionalChannels) == 9  # 8 LEDs + 1 base channel


def test_particulate_matter_sensor(fake_home: Home):
    with no_ssl_verification():
        d = fake_home.search_device_by_id("3014F7110000000000000SFD")
        assert isinstance(d, ParticulateMatterSensor)
        assert d.label == "Fine Dust Sensor"
        assert d.modelType == "HmIP-SFD"

        assert d.actualTemperature == 19.5
        assert d.humidity == 35
        assert d.particulateMassConcentrationTen == 15.8
        assert d.particulateMassConcentrationTwoPointFive == 7.4
        assert d.particulateMassConcentrationOne == 3.2

        c = d.functionalChannels[1]
        assert isinstance(c, ParticulateMatterSensorChannel)
        assert c.actualTemperature == 19.5
        assert c.humidity == 35
        assert c.airQualityIndexTen == 12.3
        assert c.airQualityIndexTwoPointFive == 8.7
        assert c.particulateMassConcentrationOne == 3.2
        assert c.particulateMassConcentrationOneAverage == 3.5
        assert c.particulateMassConcentrationTen == 15.8
        assert c.particulateMassConcentrationTenAverage == 16.1
        assert c.particulateMassConcentrationTwoPointFive == 7.4
        assert c.particulateMassConcentrationTwoPointFiveAverage == 7.9
        assert c.particulateNumberConcentrationOne == 520.0
        assert c.particulateNumberConcentrationTen == 680.0
        assert c.particulateNumberConcentrationTwoPointFive == 610.0
        assert c.particulateTypicalSize == 0.45


def test_full_flush_wiegand_interface(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000FWI")
    assert isinstance(d, FullFlushWiegandInterface)
    assert d.label == "Wiegand Interface"
    assert d.modelType == "HmIP-FWI"

    # Device-level convenience properties from channel 0
    assert d.doorBellLabel == "Klingelkontakt"
    assert d.sabotage is False
    assert d.blockedSabotage is False
    assert d.blockedWrongCodePermanently is False
    assert d.blockedWrongCodeTemporarily is False

    # Channel 0: DEVICE_BLOCKING_WITH_TEACHABLE_CODE
    c0 = d.functionalChannels[0]
    assert isinstance(c0, DeviceBlockingWithTeachableCodeChannel)
    assert c0.contactType == "NORMALLY_OPEN"
    assert c0.doorBellLabel == "Klingelkontakt"
    assert c0.doorBellSensorEventTimestamp == 1700000000000
    assert c0.blockedSabotage is False
    assert c0.blockedWrongCodePermanently is False
    assert c0.blockedWrongCodeTemporarily is False
    assert c0.blockingPermanentAttempts == 0
    assert c0.blockingTemporaryAttempts == 5
    assert c0.sabotage is False
    assert c0.code01Used is True
    assert c0.code02Used is False
    assert c0.code20Used is False
    assert len(c0.codeLabels) == 20
    assert c0.codeLabels[0] == "Hauptcode"
    assert c0.codeLabels[1] is None

    # Channels 1-8: CODE_PROTECTED_SINGLE_ACTION_CHANNEL
    for i in range(1, 9):
        c = d.functionalChannels[i]
        assert isinstance(c, CodeProtectedSingleActionChannel)
        assert c.actionParameter == "NOT_CUSTOMISABLE"
        assert c.authorized is None
        assert c.codeSelections == []

    # Channel 9: SWITCH_CHANNEL
    c9 = d.functionalChannels[9]
    assert isinstance(c9, SwitchChannel)
    assert c9.on is False

    # Total channels: 1 base + 8 action + 1 switch
    assert len(d.functionalChannels) == 10


def test_supported_feature_attribute_map_values_are_lists():
    """All values in Device._supportedFeatureAttributeMap must be lists.

    The parser at device.py iterates ``map[feature]`` to call
    ``set_attr_from_dict(attribute, c)`` per attribute. A bare string is
    iterated character-by-character, silently producing garbage attribute
    names like ``c``/``o``/``l`` (regression: e.g. ``IOptionalFeatureColor-
    Temperature`` mapped to the bare string ``"colorTemperature"``, so the
    ``colorTemperature`` attribute was never set).
    """
    from homematicip.device import Device

    for key, value in Device._supportedFeatureAttributeMap.items():
        assert isinstance(value, list), (
            f"Map value for {key!r} must be a list of attribute names, got {type(value).__name__}"
        )


def test_set_lock_state_returns_result_from_async():
    """Sync wrapper must return what _run_non_async returns (regression:
    used to drop the return value, breaking callers that relied on it)."""
    from unittest.mock import patch

    from homematicip.base.enums import LockState
    from homematicip.device import DoorLockDrive
    drive = DoorLockDrive(connection=None)
    sentinel = {"result": "ok"}
    with patch.object(drive, "_run_non_async", return_value=sentinel) as m:
        result = drive.set_lock_state(LockState.LOCKED)
    assert result is sentinel
    m.assert_called_once()
