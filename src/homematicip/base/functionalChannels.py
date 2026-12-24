from collections import defaultdict
from collections.abc import Iterable
from typing import Any

from homematicip.base.enums import *
from homematicip.base.homematicip_object import HomeMaticIPObject
from homematicip.commands import functional_channel_commands
from homematicip.group import Group

LOGGER = logging.getLogger(__name__)


class FunctionalChannel(HomeMaticIPObject):
    """this is the base class for the functional channels"""

    def __init__(self, device, connection):
        super().__init__(connection)
        self._on_channel_event_handler = []
        self.index = -1
        self.groupIndex = -1
        self.label = ""
        self.groupIndex = -1
        self.functionalChannelType: str = ""
        self.groups = Iterable[Group]
        self.device = device
        self.channelRole: str = ""
        self.supportedOptionalFeatures: dict[str, bool] = {}
        self._connection = None

    def add_on_channel_event_handler(self, handler):
        """Adds an event handler to the update method. Fires when a device
        is updated."""
        self._on_channel_event_handler.append(handler)

    def remove_on_channel_event_handler(self, handler):
        """Remove an event handler added with add_on_channel_event_handler."""
        if handler in self._on_channel_event_handler:
            self._on_channel_event_handler.remove(handler)

    def fire_channel_event(self, *args, **kwargs):
        """Trigger the methods tied to _on_channel_event"""
        for _handler in self._on_channel_event_handler:
            _handler(*args, **kwargs)

    def from_json(self, js, groups: Iterable[Group]):
        """this function will load the functional channel object
        from a json object and the given groups

        Args:
            js(dict): the json object
            groups(Iterable[Group]): the groups for referencing
        """
        self._connection = self.device._connection
        self.index = js["index"]
        self.groupIndex = js["groupIndex"]
        self.label = js["label"]
        self.set_attr_from_dict("channelRole", js)
        self.supportedOptionalFeatures = dict(js.get("supportedOptionalFeatures") or {})
        self.functionalChannelType = FunctionalChannelType.from_str(
            js["functionalChannelType"], js["functionalChannelType"]
        )
        self.groups = []
        for gid in js["groups"]:
            for g in groups:
                if g.id == gid:
                    self.groups.append(g)
                    break

        super().from_json(js)

    def __str__(self):
        return "{} {} Index({})".format(
            self.functionalChannelType,
            self.label if self.label else "unknown",
            self.index,
        )


class DeviceBaseChannel(FunctionalChannel):
    """this is the representative of the DEVICE_BASE channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.unreach = None
        self.lowBat = None
        self.routerModuleSupported = False
        self.routerModuleEnabled = False
        self.rssiDeviceValue = 0
        self.rssiPeerValue = 0
        self.dutyCycle = False
        self.configPending = False
        self.coProFaulty = None
        self.coProRestartNeeded = None
        self.coProUpdateFailure = None
        self.deviceOverheated = None
        self.deviceOverloaded = None
        self.deviceUndervoltage = None
        self.temperatureOutOfRange = None
        self.identifySupported = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.unreach = js["unreach"]
        self.lowBat = js["lowBat"]
        self.routerModuleSupported = js["routerModuleSupported"]
        self.routerModuleEnabled = js["routerModuleEnabled"]
        self.rssiDeviceValue = js.get("rssiDeviceValue")
        self.rssiPeerValue = js.get("rssiPeerValue")
        self.dutyCycle = js["dutyCycle"]
        self.configPending = js["configPending"]
        # Optional feature flags can be missing in newer payloads; default to False
        sof = defaultdict(lambda: False, js.get("supportedOptionalFeatures") or {})
        if sof.get("IFeatureDeviceCoProError", False):
            self.coProFaulty = js.get("coProFaulty")
        if sof.get("IFeatureDeviceCoProRestart", False):
            self.coProRestartNeeded = js.get("coProRestartNeeded")
        if sof.get("IFeatureDeviceCoProUpdate", False):
            self.coProUpdateFailure = js.get("coProUpdateFailure")
        if sof.get("IFeatureDeviceOverheated", False):
            self.deviceOverheated = js.get("deviceOverheated")
        if sof.get("IFeatureDeviceOverloaded", False):
            self.deviceOverloaded = js.get("deviceOverloaded")
        if sof.get("IFeatureDeviceTemperatureOutOfRange", False):
            self.temperatureOutOfRange = js.get("temperatureOutOfRange")
        if sof.get("IFeatureDeviceUndervoltage", False):
            self.deviceUndervoltage = js.get("deviceUndervoltage")
        self.identifySupported = sof["IFeatureDeviceIdentify"]

    def set_identify(self):
        return self._run_non_async(self.async_set_identify)

    async def async_set_identify(self):
        return await functional_channel_commands.set_identify_async(self._connection, self.device.id, self.index)


class DeviceBlockingChannel(FunctionalChannel):
    """this is the representative of the DEVICE_BLOCKING channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.controlsMountingOrientation = None
        self.daliBusState = None
        self.defaultLinkedGroup = []
        self.deviceAliveSignalEnabled = None
        self.deviceCommunicationError = None
        self.deviceDriveError = None
        self.deviceDriveModeError = None
        self.deviceOperationMode = None
        self.devicePowerFailureDetected = None
        self.displayContrast = None
        self.displayMode = None
        self.displayMountingOrientation = None
        self.invertedDisplayColors = None
        self.lockJammed = None
        self.mountingOrientation = None
        self.multicastRoutingEnabled = False
        self.operationDays = None
        self.particulateMatterSensorCommunicationError = None
        self.particulateMatterSensorError = None
        self.powerShortCircuit = None
        self.profilePeriodLimitReached = None
        self.sabotage = False
        self.sensorCommunicationError = None
        self.sensorError = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.controlsMountingOrientation = js.get("controlsMountingOrientation")
        self.daliBusState = js.get("daliBusState")
        self.defaultLinkedGroup = js.get("defaultLinkedGroup", [])
        self.deviceAliveSignalEnabled = js.get("deviceAliveSignalEnabled")
        self.deviceCommunicationError = js.get("deviceCommunicationError")
        self.deviceDriveError = js.get("deviceDriveError")
        self.deviceDriveModeError = js.get("deviceDriveModeError")
        self.deviceOperationMode = js.get("deviceOperationMode")
        self.devicePowerFailureDetected = js.get("devicePowerFailureDetected")
        self.displayContrast = js.get("displayContrast")
        self.displayMode = js.get("displayMode")
        self.displayMountingOrientation = js.get("displayMountingOrientation")
        self.invertedDisplayColors = js.get("invertedDisplayColors")
        self.lockJammed = js.get("lockJammed")
        self.mountingOrientation = js.get("mountingOrientation")
        self.multicastRoutingEnabled = js.get("multicastRoutingEnabled", False)
        self.operationDays = js.get("operationDays")
        self.particulateMatterSensorCommunicationError = js.get("particulateMatterSensorCommunicationError")
        self.particulateMatterSensorError = js.get("particulateMatterSensorError")
        self.powerShortCircuit = js.get("powerShortCircuit")
        self.profilePeriodLimitReached = js.get("profilePeriodLimitReached")
        self.sabotage = js.get("sabotage", False)
        self.sensorCommunicationError = js.get("sensorCommunicationError")
        self.sensorError = js.get("sensorError")


class DeviceBlockingWithTeachableCodeChannel(DeviceBlockingChannel):
    """this is the representative of the DEVICE_BLOCKING_WITH_TEACHABLE_CODE channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.blockedSabotage = None
        self.blockedWrongCodePermanently = None
        self.blockedWrongCodeTemporarily = None
        self.blockingPermanentAttempts = 0
        self.blockingTemporaryAttempts = 0
        self.code01Used = None
        self.code02Used = None
        self.code03Used = None
        self.code04Used = None
        self.code05Used = None
        self.code06Used = None
        self.code07Used = None
        self.code08Used = None
        self.code09Used = None
        self.code10Used = None
        self.code11Used = None
        self.code12Used = None
        self.code13Used = None
        self.code14Used = None
        self.code15Used = None
        self.code16Used = None
        self.code17Used = None
        self.code18Used = None
        self.code19Used = None
        self.code20Used = None
        self.codeLabels = []
        self.contactType = None
        self.doorBellLabel = None
        self.doorBellSensorEventTimestamp = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("blockedSabotage", js)
        self.set_attr_from_dict("blockedWrongCodePermanently", js)
        self.set_attr_from_dict("blockedWrongCodeTemporarily", js)
        self.set_attr_from_dict("blockingPermanentAttempts", js)
        self.set_attr_from_dict("blockingTemporaryAttempts", js)
        for i in range(1, 21):
            self.set_attr_from_dict(f"code{i:02d}Used", js)
        self.set_attr_from_dict("codeLabels", js)
        self.set_attr_from_dict("contactType", js)
        self.set_attr_from_dict("doorBellLabel", js)
        self.set_attr_from_dict("doorBellSensorEventTimestamp", js)


class SwitchChannel(FunctionalChannel):
    """this is the representative of the SWITCH_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.on = False
        self.powerUpSwitchState = ""
        self.profileMode = None
        self.userDesiredProfileMode = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.on = js["on"]
        self.powerUpSwitchState = js.get("powerUpSwitchState", "")
        self.profileMode = js["profileMode"]
        self.userDesiredProfileMode = js["userDesiredProfileMode"]

    def set_switch_state(self, on=True):
        return self._run_non_async(self.async_set_switch_state, on)

    def turn_on(self):
        return self.set_switch_state(True)

    def turn_off(self):
        return self.set_switch_state(False)

    async def async_set_switch_state(self, on=True):
        return await functional_channel_commands.set_switch_state_async(
            self._connection, self.device.id, self.index, on
        )

    async def async_turn_on(self):
        return await self.async_set_switch_state(True)

    async def async_turn_off(self):
        return await self.async_set_switch_state(False)


class ExternalSwitchChannel(SwitchChannel):
    """this is the representative of the EXTERNAL_SWITCH_CHANNEL channel"""

    def from_json(self, js, groups: Iterable[Group]):
        FunctionalChannel.from_json(self, js, groups)
        self.on = js.get("on", False)
        self.powerUpSwitchState = js.get("powerUpSwitchState", "")
        self.profileMode = js.get("profileMode")
        self.userDesiredProfileMode = js.get("userDesiredProfileMode")


class AccelerationSensorChannel(FunctionalChannel):
    """this is the representative of the ACCELERATION_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float:
        self.accelerationSensorEventFilterPeriod = 100.0
        #:AccelerationSensorMode:
        self.accelerationSensorMode = AccelerationSensorMode.ANY_MOTION
        #:AccelerationSensorNeutralPosition:
        self.accelerationSensorNeutralPosition = (
            AccelerationSensorNeutralPosition.HORIZONTAL
        )
        #:AccelerationSensorSensitivity:
        self.accelerationSensorSensitivity = (
            AccelerationSensorSensitivity.SENSOR_RANGE_2G
        )
        #:int:
        self.accelerationSensorTriggerAngle = 0
        #:bool:
        self.accelerationSensorTriggered = False
        #:NotificationSoundType:
        self.notificationSoundTypeHighToLow = NotificationSoundType.SOUND_NO_SOUND
        #:NotificationSoundType:
        self.notificationSoundTypeLowToHigh = NotificationSoundType.SOUND_NO_SOUND

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("accelerationSensorEventFilterPeriod", js)
        self.set_attr_from_dict("accelerationSensorMode", js, AccelerationSensorMode)
        self.set_attr_from_dict(
            "accelerationSensorNeutralPosition", js, AccelerationSensorNeutralPosition
        )
        self.set_attr_from_dict(
            "accelerationSensorSensitivity", js, AccelerationSensorSensitivity
        )
        self.set_attr_from_dict("accelerationSensorTriggerAngle", js)
        self.set_attr_from_dict("accelerationSensorTriggered", js)
        self.set_attr_from_dict(
            "notificationSoundTypeHighToLow", js, NotificationSoundType
        )
        self.set_attr_from_dict(
            "notificationSoundTypeLowToHigh", js, NotificationSoundType
        )

    def set_acceleration_sensor_mode(self, mode: AccelerationSensorMode):
        return self._run_non_async(self.async_set_acceleration_sensor_mode, mode)

    async def async_set_acceleration_sensor_mode(self, mode):
        return await functional_channel_commands.set_acceleration_sensor_mode_async(
            self._connection, self.device.id, self.index, mode
        )

    def set_acceleration_sensor_neutral_position(
            self, neutralPosition: AccelerationSensorNeutralPosition
    ):
        return self._run_non_async(
            self.async_set_acceleration_sensor_neutral_position, neutralPosition
        )

    async def async_set_acceleration_sensor_neutral_position(
            self, neutralPosition: AccelerationSensorNeutralPosition
    ):
        return await functional_channel_commands.set_acceleration_sensor_neutral_position_async(
            self._connection, self.device.id, self.index, neutralPosition
        )

    def set_acceleration_sensor_sensitivity(
            self, sensitivity: AccelerationSensorSensitivity
    ):
        return self._run_non_async(
            self.async_set_acceleration_sensor_sensitivity, sensitivity)

    async def async_set_acceleration_sensor_sensitivity(
            self, sensitivity: AccelerationSensorSensitivity
    ):
        return await functional_channel_commands.set_acceleration_sensor_sensitivity_async(
            self._connection, self.device.id, self.index, sensitivity
        )

    def set_acceleration_sensor_trigger_angle(self, angle: int):
        return self._run_non_async(
            self.async_set_acceleration_sensor_trigger_angle, angle
        )

    async def async_set_acceleration_sensor_trigger_angle(self, angle: int):
        return await functional_channel_commands.set_acceleration_sensor_trigger_angle_async(
            self._connection, self.device.id, self.index, angle
        )

    def set_acceleration_sensor_event_filter_period(self, period: float):
        return self._run_non_async(
            self.async_set_acceleration_sensor_event_filter_period, period
        )

    async def async_set_acceleration_sensor_event_filter_period(self, period: float):
        return await functional_channel_commands.set_acceleration_sensor_event_filter_period_async(
            self._connection, self.device.id, self.index, period
        )

    def set_notification_sound_type(
            self, soundType: NotificationSoundType, isHighToLow: bool
    ):
        return self._run_non_async(
            self.async_set_notification_sound_type, soundType, isHighToLow
        )

    async def async_set_notification_sound_type(
            self, soundType: NotificationSoundType, isHighToLow: bool
    ):
        data = {
            "channelIndex": self.index,
            "deviceId": self.device.id,
            "notificationSoundType": str(soundType),
            "highToLow": isHighToLow,
        }
        return await self._rest_call_async(
            "device/configuration/setNotificationSoundType", data
        )


class BlindChannel(FunctionalChannel):
    """this is the representative of the BLIND_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.blindModeActive = False
        self.bottomToTopReferenceTime = 0.0
        self.changeOverDelay = 0.0
        self.delayCompensationValue = 0.0
        self.endpositionAutoDetectionEnabled = False
        self.previousShutterLevel = None
        self.previousSlatsLevel = None
        self.processing = None
        self.profileMode = None
        self.shutterLevel = 0.0
        self.selfCalibrationInProgress = None
        self.supportingDelayCompensation = None
        self.supportingEndpositionAutoDetection = None
        self.supportingSelfCalibration = None
        self.slatsLevel = 0.0
        self.slatsReferenceTime = 0.0
        self.topToBottomReferenceTime = 0.0
        self.userDesiredProfileMode = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.blindModeActive = js["blindModeActive"]
        self.bottomToTopReferenceTime = js["bottomToTopReferenceTime"]
        self.changeOverDelay = js["changeOverDelay"]
        self.delayCompensationValue = js["delayCompensationValue"]
        self.endpositionAutoDetectionEnabled = js["endpositionAutoDetectionEnabled"]
        self.previousShutterLevel = js["previousShutterLevel"]
        self.previousSlatsLevel = js["previousSlatsLevel"]
        self.processing = js["processing"]
        self.profileMode = js["profileMode"]
        self.shutterLevel = js["shutterLevel"]
        self.slatsLevel = js["slatsLevel"]
        self.selfCalibrationInProgress = js["selfCalibrationInProgress"]
        self.supportingDelayCompensation = js["supportingDelayCompensation"]
        self.supportingEndpositionAutoDetection = js[
            "supportingEndpositionAutoDetection"
        ]
        self.supportingSelfCalibration = js["supportingSelfCalibration"]
        self.slatsReferenceTime = js["slatsReferenceTime"]
        self.topToBottomReferenceTime = js["topToBottomReferenceTime"]
        self.userDesiredProfileMode = js["userDesiredProfileMode"]

    def set_slats_level(self, slatsLevel=0.0, shutterLevel=None):
        """sets the slats and shutter level

        Args:
            slatsLevel(float): the new level of the slats. 0.0 = open, 1.0 = closed,
            shutterLevel(float): the new level of the shutter. 0.0 = open, 1.0 = closed, None = use the current value
            channelIndex(int): the channel to control
        Returns:
            the result of the _restCall
        """
        return self._run_non_async(
            self.async_set_slats_level, slatsLevel, shutterLevel
        )

    async def async_set_slats_level(self, slatsLevel=0.0, shutterLevel=None):
        if shutterLevel is None:
            shutterLevel = self.shutterLevel

        return await functional_channel_commands.set_slats_level_async(
            self._connection, self.device.id, self.index, slatsLevel, shutterLevel
        )

    def set_shutter_level(self, level=0.0):
        """sets the shutter level

        Args:
            level(float): the new level of the shutter. 0.0 = open, 1.0 = closed
            channelIndex(int): the channel to control
        Returns:
            the result of the _restCall
        """
        return self._run_non_async(self.async_set_shutter_level, level)

    async def async_set_shutter_level(self, level=0.0):
        return await functional_channel_commands.set_shutter_level_async(
            self._connection, self.device.id, self.index, level
        )

    def stop(self):
        """stops the current shutter operation

        Returns:
            the result of the _restCall
        """
        self.set_shutter_stop()

    async def async_stop(self):
        return self.async_set_shutter_stop()

    def set_shutter_stop(self):
        """stops the current operation
        Returns:
            the result of the _restCall
        """
        return self._run_non_async(self.async_set_shutter_stop)

    async def async_set_shutter_stop(self):
        return await functional_channel_commands.set_shutter_stop_async(
            self._connection, self.device.id, self.index
        )


class DeviceBaseFloorHeatingChannel(DeviceBaseChannel):
    """this is the representative of the DEVICE_BASE_FLOOR_HEATING channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.coolingEmergencyValue = 0
        self.frostProtectionTemperature = 0.0
        self.heatingEmergencyValue = 0.0
        self.minimumFloorHeatingValvePosition = 0.0
        self.pulseWidthModulationAtLowFloorHeatingValvePositionEnabled = False
        self.temperatureOutOfRange = False
        self.valveProtectionDuration = 0
        self.valveProtectionSwitchingInterval = 20

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("coolingEmergencyValue", js)
        self.set_attr_from_dict("frostProtectionTemperature", js)
        self.set_attr_from_dict("heatingEmergencyValue", js)
        self.set_attr_from_dict("minimumFloorHeatingValvePosition", js)
        self.set_attr_from_dict("pulseWidthModulationAtLowFloorHeatingValvePositionEnabled", js)
        self.set_attr_from_dict("temperatureOutOfRange", js)
        self.set_attr_from_dict("valveProtectionDuration", js)
        self.set_attr_from_dict("valveProtectionSwitchingInterval", js)

    def set_minimum_floor_heating_valve_position(
            self, minimumFloorHeatingValvePosition: float
    ):
        """sets the minimum floot heating valve position

        Args:
            minimumFloorHeatingValvePosition(float): the minimum valve position. must be between 0.0 and 1.0

        Returns:
            the result of the _restCall
        """
        return self._run_non_async(
            self.async_set_minimum_floor_heating_valve_position,
            minimumFloorHeatingValvePosition,
        )

    async def async_set_minimum_floor_heating_valve_position(
            self, minimumFloorHeatingValvePosition: float
    ):
        return await functional_channel_commands.set_minimum_floor_heating_valve_position_async(
            self._connection, self.device.id, self.index, minimumFloorHeatingValvePosition
        )


class DeviceOperationLockChannel(DeviceBaseChannel):
    """this is the representative of the DEVICE_OPERATIONLOCK channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.operationLockActive = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.operationLockActive = js["operationLockActive"]

    def set_operation_lock(self, operationLock=True):
        return self._run_non_async(self.async_set_operation_lock, operationLock)

    async def async_set_operation_lock(self, operationLock=True):
        return await functional_channel_commands.set_operation_lock_async(
            self._connection, self.device.id, self.index, operationLock
        )


class DeviceOperationLockChannelWithSabotage(DeviceOperationLockChannel):
    """this is the representation of the DeviceOperationLockChannelWithSabotage channel"""


class DimmerChannel(FunctionalChannel):
    """this is the representative of the DIMMER_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.dimLevel = 0
        self.profileMode = None
        self.userDesiredProfileMode = None
        self.on: bool | None = None
        self.dimmingMode: DimmingMode | None = None
        self.rampTime: float | None = None
        self.dimLevelHighest: float | None = None
        self.dimLevelLowest: float | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.dimLevel = js["dimLevel"]
        self.profileMode = js["profileMode"]
        self.userDesiredProfileMode = js["userDesiredProfileMode"]
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("dimmingMode", js, DimmingMode)
        self.set_attr_from_dict("rampTime", js)
        self.set_attr_from_dict("dimLevelHighest", js)
        self.set_attr_from_dict("dimLevelLowest", js)

    def set_dim_level(self, dimLevel=0.0):
        return self._run_non_async(self.async_set_dim_level, dimLevel)

    async def async_set_dim_level(self, dimLevel=0.0):
        return await functional_channel_commands.set_dim_level_async(
            self._connection, self.device.id, self.index, dimLevel
        )


class DistanceSensorChannel(FunctionalChannel):
    """this is the representative of the DISTANCE_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float:
        self.distance = None
        #:float:
        self.calculatedHeight = None
        #:bool:
        self.heightActivated = False
        #:float:
        self.referenceHeight = None
        #:int:
        self.measuringInterval = None
        #:str: kept as the raw string, the full value set is unknown
        self.distanceSensorVoltage = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("distance", js)
        self.set_attr_from_dict("calculatedHeight", js)
        self.set_attr_from_dict("heightActivated", js)
        self.set_attr_from_dict("referenceHeight", js)
        self.set_attr_from_dict("measuringInterval", js)
        self.set_attr_from_dict("distanceSensorVoltage", js)


class DoorChannel(FunctionalChannel):
    """this is the representative of the DoorChannel channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.doorState = DoorState.POSITION_UNKNOWN
        self.on = False
        self.processing = False
        self.ventilationPositionSupported = True

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.doorState = js["doorState"]
        self.on = js["on"]
        self.processing = js["processing"]
        self.ventilationPositionSupported = js["ventilationPositionSupported"]

    def send_door_command(self, doorCommand=DoorCommand.STOP):
        return self._run_non_async(self.async_send_door_command, doorCommand)

    async def async_send_door_command(self, doorCommand=DoorCommand.STOP):
        return await functional_channel_commands.send_door_command_async(
            self._connection, self.device.id, self.index, str(doorCommand)
        )


class DoorLockChannel(FunctionalChannel):
    """This respresents of the DoorLockChannel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.autoRelockDelay = False
        self.doorHandleType = "UNKNOWN"
        self.doorLockDirection = False
        self.doorLockNeutralPosition = False
        self.doorLockTurns = False
        self.lockState = LockState.UNLOCKED
        self.motorState = MotorState.STOPPED

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.autoRelockDelay = js["autoRelockDelay"]
        self.doorHandleType = js["doorHandleType"]
        self.doorLockDirection = js["doorLockDirection"]
        self.doorLockNeutralPosition = js["doorLockNeutralPosition"]
        self.doorLockTurns = js["doorLockTurns"]
        self.lockState = LockState.from_str(js["lockState"])
        self.motorState = MotorState.from_str(js["motorState"])

    def set_lock_state(self, doorLockState: LockState, pin=""):
        """sets the door lock state

        Args:
            doorLockState(float): the state of the door. See LockState from base/enums.py
            pin(string): Pin, if specified.
            channelIndex(int): the channel to control. Normally the channel from DOOR_LOCK_CHANNEL is used.
        Returns:
            the result of the _restCall
        """
        return self._run_non_async(
            self.async_set_lock_state, doorLockState, pin
        )

    async def async_set_lock_state(self, doorLockState: LockState, pin=""):
        """sets the door lock state

        Args:
            doorLockState(float): the state of the door. See LockState from base/enums.py
            pin(string): Pin, if specified.
            channelIndex(int): the channel to control. Normally the channel from DOOR_LOCK_CHANNEL is used.
        Returns:
            the result of the _restCall
        """
        return await functional_channel_commands.set_lock_state_async(
            self._connection, self.device.id, self.index, doorLockState, pin
        )


class DoorLockProChannel(DoorLockChannel):
    """This represents the DOOR_LOCK_PRO_CHANNEL channel (HmIP-DLP)"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.autoRelockEnabled = False
        self.doorLockEndStopOffsetLocked = ""
        self.doorLockEndStopOffsetOpen = ""
        self.doorLockInputActionLongPress = ""
        self.doorLockInputActionShortPress = ""
        self.doorOpeningDirection = ""
        self.lockSilenceMode = ""
        self.lockStateChangeReason = ""
        self.sabotageAcceleration = False
        self.sabotageBattery = False
        self.sabotageMagneticField = False
        self.sabotageVertical = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.autoRelockEnabled = js.get("autoRelockEnabled", False)
        self.doorLockEndStopOffsetLocked = js.get("doorLockEndStopOffsetLocked", "")
        self.doorLockEndStopOffsetOpen = js.get("doorLockEndStopOffsetOpen", "")
        self.doorLockInputActionLongPress = js.get("doorLockInputActionLongPress", "")
        self.doorLockInputActionShortPress = js.get("doorLockInputActionShortPress", "")
        self.doorOpeningDirection = js.get("doorOpeningDirection", "")
        self.lockSilenceMode = js.get("lockSilenceMode", "")
        self.lockStateChangeReason = js.get("lockStateChangeReason", "")
        self.sabotageAcceleration = js.get("sabotageAcceleration", False)
        self.sabotageBattery = js.get("sabotageBattery", False)
        self.sabotageMagneticField = js.get("sabotageMagneticField", False)
        self.sabotageVertical = js.get("sabotageVertical", False)


class DoorLockSensorBaseChannel(FunctionalChannel):
    """This represents the DOOR_LOCK_SENSOR_BASE_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.lockState = LockState.UNLOCKED

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.lockState = LockState.from_str(js.get("lockState", "UNLOCKED"))


class MagneticDoorSensorChannel(FunctionalChannel):
    """This represents the MAGNETIC_DOOR_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.eventDelay = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.eventDelay = js.get("eventDelay", 0)


class DoorSwitchChannel(FunctionalChannel):
    """this is the representative of the DOOR_SWITCH_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.impulseDuration = 0
        self.processing = False
        self.doorLockActive = False
        self.internalLinkConfiguration = None
        self.multiModeInputMode = None
        self.profileMode = None
        self.userDesiredProfileMode = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("impulseDuration", js)
        self.set_attr_from_dict("processing", js)
        self.set_attr_from_dict("doorLockActive", js)
        self.set_attr_from_dict("internalLinkConfiguration", js)
        self.set_attr_from_dict("multiModeInputMode", js, MultiModeInputMode)
        self.set_attr_from_dict("profileMode", js, ProfileMode)
        self.set_attr_from_dict("userDesiredProfileMode", js, ProfileMode)

    def send_start_impulse(self):
        return self._run_non_async(self.async_send_start_impulse)

    async def async_send_start_impulse(self):
        return await functional_channel_commands.start_impulse_async(
            self._connection, self.device.id, self.index
        )

    def set_door_lock_active(self, door_lock_active: bool, pin: str | None = None):
        """Hold the door released ("always open") with ``True``, lock it with ``False``.

        See :func:`homematicip.commands.functional_channel_commands.set_door_lock_active_async`.
        """
        return self._run_non_async(
            lambda: self.async_set_door_lock_active(door_lock_active, pin)
        )

    async def async_set_door_lock_active(self, door_lock_active: bool, pin: str | None = None):
        return await functional_channel_commands.set_door_lock_active_async(
            self._connection, self.device.id, self.index, door_lock_active, pin
        )


class EnergySensorInterfaceChannel(FunctionalChannel):
    """EnergySensorInterfaceChannel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.connectedEnergySensorType = None
        self.currentGasFlow = None
        self.currentPowerConsumption = None
        self.energyCounterOne = 0.0
        self.energyCounterOneType = ""
        self.energyCounterThree = 0.0
        self.energyCounterThreeType = ""
        self.energyCounterTwo = 0.0
        self.energyCounterTwoType = ""
        self.energyMeterRole = None
        self.gasVolume = None
        self.gasVolumePerImpulse = None
        self.impulsesPerKWH = None
        self.waterFlow = None
        self.waterVolume = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.connectedEnergySensorType = js["connectedEnergySensorType"]
        self.currentGasFlow = js["currentGasFlow"]
        self.currentPowerConsumption = js["currentPowerConsumption"]
        self.energyCounterOne = js["energyCounterOne"]
        self.energyCounterOneType = js["energyCounterOneType"]
        self.energyCounterThree = js["energyCounterThree"]
        self.energyCounterThreeType = js["energyCounterThreeType"]
        self.energyCounterTwo = js["energyCounterTwo"]
        self.energyCounterTwoType = js["energyCounterTwoType"]
        self.set_attr_from_dict("energyMeterRole", js)
        self.gasVolume = js["gasVolume"]
        self.gasVolumePerImpulse = js["gasVolumePerImpulse"]
        self.impulsesPerKWH = js["impulsesPerKWH"]
        self.set_attr_from_dict("waterFlow", js)
        self.set_attr_from_dict("waterVolume", js)


class EnergySensorInterfaceInductiveChannel(FunctionalChannel):
    """this represents the ENERGY_SENSORS_INTERFACE_INDUCTIVE_CHANNEL of the HmIP-ESI-I"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.currentGasFlow = None
        self.gasVolume = None
        self.gasVolumePerImpulse = None
        self.lastLeakWarningTimestamp = None
        self.leakWarningActive = None
        self.leakWarningDuration = None
        self.waterFlow = None
        self.waterVolume = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("currentGasFlow", js)
        self.set_attr_from_dict("gasVolume", js)
        self.set_attr_from_dict("gasVolumePerImpulse", js)
        self.set_attr_from_dict("lastLeakWarningTimestamp", js)
        self.set_attr_from_dict("leakWarningActive", js)
        self.set_attr_from_dict("leakWarningDuration", js)
        self.set_attr_from_dict("waterFlow", js)
        self.set_attr_from_dict("waterVolume", js)


class ImpulseOutputChannel(FunctionalChannel):
    """this is the representation of the IMPULSE_OUTPUT_CHANNEL"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.impulseDuration = js["impulseDuration"]
        self.processing = js["processing"]

    def send_start_impulse(self):
        """Toggle Wall mounted Garage Door Controller."""
        return self._run_non_async(self.async_send_start_impulse)

    async def async_send_start_impulse(self):
        return await functional_channel_commands.start_impulse_async(
            self._connection, self.device.id, self.index
        )


class MultiModeInputChannel(FunctionalChannel):
    """this is the representative of the MULTI_MODE_INPUT_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.binaryBehaviorType = BinaryBehaviorType.NORMALLY_OPEN
        self.multiModeInputMode = MultiModeInputMode.BINARY_BEHAVIOR
        self.windowState = WindowState.OPEN
        self.doorBellSensorEventTimestamp = None
        self.corrosionPreventionActive = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("binaryBehaviorType", js, BinaryBehaviorType)
        self.set_attr_from_dict("multiModeInputMode", js, MultiModeInputMode)
        self.set_attr_from_dict("windowState", js, WindowState)
        self.set_attr_from_dict("doorBellSensorEventTimestamp", js)
        self.set_attr_from_dict("corrosionPreventionActive", js)

    def __str__(self):
        return f"{super().__str__()} binaryBehaviorType({self.binaryBehaviorType}) channelRole({self.channelRole}) multiModeInputMode({self.multiModeInputMode}) windowState({self.windowState}) doorBellSensorEventTimestamp({self.doorBellSensorEventTimestamp}) corrosionPreventionActive({self.corrosionPreventionActive})"


class MultiModeLockInputChannel(MultiModeInputChannel):
    """this is the representative of the MULTI_MODE_LOCK_INPUT_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.actionParameter = None
        self.eventDelay = 0
        self.glassBroken = False
        self.lockState = LockState.UNLOCKED

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("actionParameter", js)
        self.set_attr_from_dict("eventDelay", js)
        self.set_attr_from_dict("glassBroken", js)
        self.set_attr_from_dict("lockState", js, LockState)


class MultiModeInputDimmerChannel(DimmerChannel):
    """this is the representative of the MULTI_MODE_INPUT_DIMMER_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.binaryBehaviorType = BinaryBehaviorType.NORMALLY_CLOSE
        self.dimLevel = 0
        self.multiModeInputMode = MultiModeInputMode.KEY_BEHAVIOR
        self.on = False
        self.profileMode = ProfileMode.AUTOMATIC
        self.userDesiredProfileMode = ProfileMode.AUTOMATIC

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("binaryBehaviorType", js, BinaryBehaviorType)
        self.set_attr_from_dict("dimLevel", js)
        self.set_attr_from_dict("multiModeInputMode", js, MultiModeInputMode)
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("profileMode", js, ProfileMode)
        self.set_attr_from_dict("userDesiredProfileMode", js, ProfileMode)


class MultiModeInputSwitchChannel(SwitchChannel):
    """this is the representative of the MULTI_MODE_INPUT_SWITCH_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.binaryBehaviorType = BinaryBehaviorType.NORMALLY_OPEN
        self.multiModeInputMode = MultiModeInputMode.SWITCH_BEHAVIOR
        self.on = False
        self.profileMode = ProfileMode.MANUAL
        self.userDesiredProfileMode = ProfileMode.MANUAL

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("binaryBehaviorType", js, BinaryBehaviorType)
        self.set_attr_from_dict("multiModeInputMode", js, MultiModeInputMode)
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("profileMode", js, ProfileMode)
        self.set_attr_from_dict("userDesiredProfileMode", js, ProfileMode)


class NotificationLightChannel(DimmerChannel, SwitchChannel):
    """this is the representative of the NOTIFICATION_LIGHT_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:boolean: is the light turned on?
        self.on = False
        #:RGBColorState:the color of the light
        self.simpleRGBColorState = RGBColorState.BLACK

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.on = js["on"]
        self.simpleRGBColorState = RGBColorState.from_str(js["simpleRGBColorState"])

        if "opticalSignalBehaviour" in js:
            self.opticalSignalBehaviour = OpticalSignalBehaviour.from_str(js["opticalSignalBehaviour"])

    def set_optical_signal(
            self,
            opticalSignalBehaviour: OpticalSignalBehaviour,
            rgb: RGBColorState,
            dimLevel: float | None = None,
    ):
        return self._run_non_async(self.async_set_optical_signal, opticalSignalBehaviour, rgb, dimLevel)

    async def async_set_optical_signal(
            self,
            opticalSignalBehaviour: OpticalSignalBehaviour,
            rgb: RGBColorState,
            dimLevel=None,
    ):
        """sets the signal type for the leds

        Args:
            opticalSignalBehaviour(OpticalSignalBehaviour): LED signal behaviour
            rgb(RGBColorState): Color
            dimLevel(float): usally 1.01. Use set_dim_level instead

        Returns:
            Result of the _restCall
        """
        if dimLevel is None:
            dimLevel = self.dimLevel

        return await functional_channel_commands.set_optical_signal_async(
            self._connection, self.device.id, self.index, str(opticalSignalBehaviour), str(rgb), dimLevel
        )

    def set_rgb_dim_level(self, rgb: RGBColorState, dimLevel: float | None = None):
        """sets the color and dimlevel of the lamp

        Args:
            channelIndex(int): the channelIndex of the lamp. Use self.topLightChannelIndex or self.bottomLightChannelIndex
            rgb(RGBColorState): the color of the lamp
            dimLevel(float): the dimLevel of the lamp. 0.0 = off, 1.0 = MAX

        Returns:
            the result of the _restCall
        """
        return self._run_non_async(self.async_set_rgb_dim_level, rgb, dimLevel)

    async def async_set_rgb_dim_level(self, rgb: RGBColorState, dimLevel: float | None = None):
        return await functional_channel_commands.set_simple_rgb_color_dim_level_async(
            self._connection, self.device.id, self.index, rgb, dimLevel
        )

    def set_rgb_dim_level_with_time(
            self,
            rgb: RGBColorState,
            dimLevel: float,
            onTime: float,
            rampTime: float,
    ):
        return self._run_non_async(self.async_set_rgb_dim_level_with_time, rgb, dimLevel, onTime, rampTime)

    async def async_set_rgb_dim_level_with_time(
            self,
            rgb: RGBColorState,
            dimLevel: float,
            onTime: float,
            rampTime: float,
    ):
        """sets the color and dimlevel of the lamp

        Args:
            channelIndex(int): the channelIndex of the lamp. Use self.topLightChannelIndex or self.bottomLightChannelIndex
            rgb(RGBColorState): the color of the lamp
            dimLevel(float): the dimLevel of the lamp. 0.0 = off, 1.0 = MAX
            onTime(float):
            rampTime(float):
        Returns:
            the result of the _restCall
        """
        return await functional_channel_commands.set_simple_rgb_color_dim_level_with_time_async(
            self._connection, self.device.id, self.index, rgb, dimLevel, onTime, rampTime
        )


class ShadingChannel(FunctionalChannel):
    """this is the representative of the SHADING_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.automationDriveSpeed = DriveSpeed.CREEP_SPEED
        self.manualDriveSpeed = DriveSpeed.CREEP_SPEED
        self.favoritePrimaryShadingPosition = 0.0
        self.favoriteSecondaryShadingPosition = 0.0
        self.primaryShadingLevel = 0.0
        self.secondaryShadingLevel = 0.0
        self.previousPrimaryShadingLevel = 0.0
        self.previousSecondaryShadingLevel = 0.0
        self.identifyOemSupported = False
        self.productId = 0
        self.primaryCloseAdjustable = False
        self.primaryOpenAdjustable = False
        self.primaryShadingStateType = ShadingStateType.NOT_EXISTENT
        self.primaryCloseAdjustable = False
        self.primaryOpenAdjustable = False
        self.primaryShadingStateType = ShadingStateType.NOT_EXISTENT
        self.profileMode = ProfileMode.MANUAL
        self.userDesiredProfileMode = ProfileMode.MANUAL
        self.processing = False
        self.shadingDriveVersion = None
        self.shadingPackagePosition = ShadingPackagePosition.NOT_USED
        self.shadingPositionAdjustmentActive = None
        self.shadingPositionAdjustmentClientId = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("automationDriveSpeed", js, DriveSpeed)
        self.set_attr_from_dict("manualDriveSpeed", js, DriveSpeed)

        self.set_attr_from_dict("favoritePrimaryShadingPosition", js)
        self.set_attr_from_dict("favoriteSecondaryShadingPosition", js)

        self.set_attr_from_dict("primaryCloseAdjustable", js)
        self.set_attr_from_dict("primaryOpenAdjustable", js)
        self.set_attr_from_dict("primaryShadingStateType", js, ShadingStateType)
        self.set_attr_from_dict("secondaryCloseAdjustable", js)
        self.set_attr_from_dict("secondaryOpenAdjustable", js)
        self.set_attr_from_dict("secondaryShadingStateType", js, ShadingStateType)

        self.set_attr_from_dict("primaryShadingLevel", js)
        self.set_attr_from_dict("secondaryShadingLevel", js)

        self.set_attr_from_dict("previousPrimaryShadingLevel", js)
        self.set_attr_from_dict("previousSecondaryShadingLevel", js)

        self.set_attr_from_dict("identifyOemSupported", js)
        self.set_attr_from_dict("productId", js)

        self.set_attr_from_dict("profileMode", js, ProfileMode)
        self.set_attr_from_dict("userDesiredProfileMode", js, ProfileMode)

        self.set_attr_from_dict("shadingDriveVersion", js)
        self.set_attr_from_dict("shadingPackagePosition", js, ShadingPackagePosition)
        self.set_attr_from_dict("shadingPositionAdjustmentActive", js)
        self.set_attr_from_dict("shadingPositionAdjustmentClientId", js)

    def set_primary_shading_level(self, primaryShadingLevel: float):
        return self._run_non_async(self.async_set_primary_shading_level, primaryShadingLevel)

    async def async_set_primary_shading_level(self, primaryShadingLevel: float):
        return await functional_channel_commands.set_primary_shading_level_async(
            self._connection, self.device.id, self.index, primaryShadingLevel
        )

    def set_secondary_shading_level(
            self, primaryShadingLevel: float, secondaryShadingLevel: float
    ):
        return self._run_non_async(
            self.async_set_secondary_shading_level,
            primaryShadingLevel,
            secondaryShadingLevel,
        )

    async def async_set_secondary_shading_level(
            self, primaryShadingLevel: float, secondaryShadingLevel: float
    ):
        return await functional_channel_commands.set_secondary_shading_level_async(
            self._connection, self.device.id, self.index, primaryShadingLevel, secondaryShadingLevel
        )

    def set_shutter_stop(self):
        return self._run_non_async(self.async_set_shutter_stop)

    async def async_set_shutter_stop(self):
        """stops the current operation
        Returns:
            the result of the _restCall
        """
        return await functional_channel_commands.set_shutter_stop_async(
            self._connection, self.device.id, self.index
        )


class ShutterChannel(FunctionalChannel):
    """this is the representative of the SHUTTER_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.shutterLevel = 0
        self.changeOverDelay = 0.0
        self.bottomToTopReferenceTime = 0.0
        self.topToBottomReferenceTime = 0.0
        self.delayCompensationValue = 0
        self.endpositionAutoDetectionEnabled = False
        self.previousShutterLevel = None
        self.processing = False
        self.profileMode = "AUTOMATIC"
        self.selfCalibrationInProgress = None
        self.supportingDelayCompensation = False
        self.supportingEndpositionAutoDetection = False
        self.supportingSelfCalibration = False
        self.userDesiredProfileMode = "AUTOMATIC"

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.shutterLevel = js["shutterLevel"]
        self.changeOverDelay = js["changeOverDelay"]
        self.delayCompensationValue = js["delayCompensationValue"]
        self.bottomToTopReferenceTime = js["bottomToTopReferenceTime"]
        self.topToBottomReferenceTime = js["topToBottomReferenceTime"]
        self.endpositionAutoDetectionEnabled = js["endpositionAutoDetectionEnabled"]
        self.previousShutterLevel = js["previousShutterLevel"]
        self.processing = js["processing"]
        self.profileMode = js["profileMode"]
        self.selfCalibrationInProgress = js["selfCalibrationInProgress"]
        self.supportingDelayCompensation = js["supportingDelayCompensation"]
        self.supportingEndpositionAutoDetection = js[
            "supportingEndpositionAutoDetection"
        ]
        self.supportingSelfCalibration = js["supportingSelfCalibration"]
        self.userDesiredProfileMode = js["userDesiredProfileMode"]

    def set_shutter_stop(self):
        return self._run_non_async(self.async_set_shutter_stop)

    async def async_set_shutter_stop(self):
        """stops the current shutter operation

        Args:
            channelIndex(int): the channel to control
        Returns:
            the result of the _restCall
        """
        return await functional_channel_commands.set_shutter_stop_async(
            self._connection, self.device.id, self.index
        )

    def set_shutter_level(self, level=0.0):
        return self._run_non_async(self.async_set_shutter_level, level)

    async def async_set_shutter_level(self, level=0.0):
        """sets the shutter level

        Args:
            level(float): the new level of the shutter. 0.0 = open, 1.0 = closed
        Returns:
            the result of the _restCall
        """
        return await functional_channel_commands.set_shutter_level_async(
            self._connection, self.device.id, self.index, level
        )


class SwitchMeasuringChannel(SwitchChannel):
    """this is the representative of the SWITCH_MEASURING_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.currentDetectionBehavior: str | None = None
        self.currentPowerConsumption: float = 0
        self.energyCounter: float = 0
        self.energyCounterTwo: float = 0
        self.energyCounterTwoType: str | None = None
        self.energyMeterMode: str | None = None
        self.powerMeasuringCategory: str | None = None
        self.powerUpSwitchState: str | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("currentDetectionBehavior", js)
        self.set_attr_from_dict("currentPowerConsumption", js)
        self.set_attr_from_dict("energyCounter", js)
        self.set_attr_from_dict("energyCounterTwo", js)
        self.set_attr_from_dict("energyCounterTwoType", js)
        self.set_attr_from_dict("energyMeterMode", js)
        self.set_attr_from_dict("powerMeasuringCategory", js)
        self.set_attr_from_dict("powerUpSwitchState", js)

    def reset_energy_counter(self):
        return self._run_non_async(self.async_reset_energy_counter)

    async def async_reset_energy_counter(self):
        return await functional_channel_commands.reset_energy_counter_async(self._connection, self.device.id,
                                                                            self.index)


class TiltVibrationSensorChannel(FunctionalChannel):
    """this is the representative of the TILT_VIBRATION_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.absoluteAngle = None
        self.accelerationSensorEventFilterPeriod = 100.0
        self.accelerationSensorMode = AccelerationSensorMode.ANY_MOTION
        self.accelerationSensorNeutralPosition = None
        self.accelerationSensorSecondTriggerAngle = None
        self.accelerationSensorSensitivity = AccelerationSensorSensitivity.SENSOR_RANGE_2G
        self.accelerationSensorTriggerAngle = 0
        self.accelerationSensorTriggered = False
        self.tiltState: str | None = None
        self.tiltVisualization: str | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("absoluteAngle", js)
        self.set_attr_from_dict("accelerationSensorEventFilterPeriod", js)
        self.set_attr_from_dict("accelerationSensorMode", js, AccelerationSensorMode)
        self.set_attr_from_dict("accelerationSensorNeutralPosition", js, AccelerationSensorNeutralPosition)
        self.set_attr_from_dict("accelerationSensorSecondTriggerAngle", js)
        self.set_attr_from_dict("accelerationSensorSensitivity", js, AccelerationSensorSensitivity)
        self.set_attr_from_dict("accelerationSensorTriggerAngle", js)
        self.set_attr_from_dict("accelerationSensorTriggered", js)
        self.set_attr_from_dict("tiltState", js)
        self.set_attr_from_dict("tiltVisualization", js)

    def set_acceleration_sensor_mode(self, mode: AccelerationSensorMode):
        return self._run_non_async(self.async_set_acceleration_sensor_mode, mode)

    async def async_set_acceleration_sensor_mode(self, mode: AccelerationSensorMode):
        return await functional_channel_commands.set_acceleration_sensor_mode_async(self._connection,
                                                                                    self.device.id, self.index,
                                                                                    str(mode))

    def set_acceleration_sensor_sensitivity(
            self, sensitivity: AccelerationSensorSensitivity
    ):
        return self._run_non_async(
            self.async_set_acceleration_sensor_sensitivity, sensitivity
        )

    async def async_set_acceleration_sensor_sensitivity(
            self, sensitivity: AccelerationSensorSensitivity
    ):
        data = {
            "channelIndex": self.index,
            "deviceId": self.device.id,
            "accelerationSensorSensitivity": str(sensitivity),
        }
        return await self._rest_call_async(
            "device/configuration/setAccelerationSensorSensitivity", data
        )

    def set_acceleration_sensor_trigger_angle(self, angle: int):
        return self._run_non_async(
            self.async_set_acceleration_sensor_trigger_angle, angle
        )

    async def async_set_acceleration_sensor_trigger_angle(self, angle: int):
        return await functional_channel_commands.set_acceleration_sensor_trigger_angle_async(
            self._connection, self.device.id, self.index, angle
        )

    def set_acceleration_sensor_event_filter_period(self, period: float):
        return self._run_non_async(
            self.async_set_acceleration_sensor_event_filter_period, period
        )

    async def async_set_acceleration_sensor_event_filter_period(self, period: float):
        return await functional_channel_commands.set_acceleration_sensor_event_filter_period_async(
            self._connection, self.device.id, self.index, period
        )


class WallMountedThermostatProChannel(FunctionalChannel):
    """this is the representative of the WALL_MOUNTED_THERMOSTAT_PRO_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.display = ClimateControlDisplay.ACTUAL
        self.setPointTemperature = 0
        self.temperatureOffset = 0
        self.actualTemperature = 0
        self.humidity = 0
        self.vaporAmount = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.temperatureOffset = js["temperatureOffset"]
        self.setPointTemperature = js["setPointTemperature"]
        self.display = ClimateControlDisplay.from_str(js["display"])
        self.actualTemperature = js["actualTemperature"]
        self.humidity = js["humidity"]
        self.vaporAmount = js["vaporAmount"]

    def set_display(
            self, display: ClimateControlDisplay = ClimateControlDisplay.ACTUAL
    ):
        return self._run_non_async(self.async_set_display, display)

    async def async_set_display(
            self, display: ClimateControlDisplay = ClimateControlDisplay.ACTUAL
    ):
        return await functional_channel_commands.set_display_async(
            self._connection, self.device.id, self.index, display
        )


class WallMountedThermostatWithCarbonChannel(WallMountedThermostatProChannel):
    """this is the representative of the WALL_MOUNTED_THERMOSTAT_WITH_CARBON_DIOXIDE_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.carbonDioxideConcentration = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("carbonDioxideConcentration", js)


class WaterSensorChannel(FunctionalChannel):
    """this is the representative of the WATER_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.acousticAlarmSignal = AcousticAlarmSignal.DISABLE_ACOUSTIC_SIGNAL
        self.acousticAlarmTiming = AcousticAlarmTiming.PERMANENT
        self.acousticWaterAlarmTrigger = WaterAlarmTrigger.NO_ALARM
        self.inAppWaterAlarmTrigger = WaterAlarmTrigger.NO_ALARM
        self.moistureDetected = False
        self.sirenWaterAlarmTrigger = WaterAlarmTrigger.NO_ALARM
        self.waterlevelDetected = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.acousticAlarmSignal = AcousticAlarmSignal.from_str(
            js["acousticAlarmSignal"]
        )
        self.acousticAlarmTiming = AcousticAlarmTiming.from_str(
            js["acousticAlarmTiming"]
        )
        self.acousticWaterAlarmTrigger = WaterAlarmTrigger.from_str(
            js["acousticWaterAlarmTrigger"]
        )
        self.inAppWaterAlarmTrigger = WaterAlarmTrigger.from_str(
            js["inAppWaterAlarmTrigger"]
        )
        self.moistureDetected = js["moistureDetected"]
        self.sirenWaterAlarmTrigger = WaterAlarmTrigger.from_str(
            js["sirenWaterAlarmTrigger"]
        )
        self.waterlevelDetected = js["waterlevelDetected"]

    def set_acoustic_alarm_signal(self, acousticAlarmSignal: AcousticAlarmSignal):
        return self._run_non_async(
            self.async_set_acoustic_alarm_signal, acousticAlarmSignal
        )

    async def async_set_acoustic_alarm_signal(
            self, acousticAlarmSignal: AcousticAlarmSignal
    ):
        return await functional_channel_commands.set_acoustic_alarm_signal_async(
            self._connection, self.device.id, self.index, str(acousticAlarmSignal)
        )

    def set_acoustic_alarm_timing(self, acousticAlarmTiming: AcousticAlarmTiming):
        return self._run_non_async(
            self.async_set_acoustic_alarm_timing, acousticAlarmTiming
        )

    async def async_set_acoustic_alarm_timing(
            self, acousticAlarmTiming: AcousticAlarmTiming
    ):
        return await functional_channel_commands.set_acoustic_alarm_timing_async(
            self._connection, self.device.id, self.index, str(acousticAlarmTiming)
        )

    def set_acoustic_water_alarm_trigger(
            self, acousticWaterAlarmTrigger: WaterAlarmTrigger
    ):
        return self._run_non_async(
            self.async_set_acoustic_water_alarm_trigger, acousticWaterAlarmTrigger
        )

    async def async_set_acoustic_water_alarm_trigger(
            self, acousticWaterAlarmTrigger: WaterAlarmTrigger
    ):
        return await functional_channel_commands.set_acoustic_water_alarm_trigger_async(
            self._connection, self.device.id, self.index, str(acousticWaterAlarmTrigger)
        )

    def set_inapp_water_alarm_trigger(self, inAppWaterAlarmTrigger: WaterAlarmTrigger):
        return self._run_non_async(
            self.async_set_inapp_water_alarm_trigger, inAppWaterAlarmTrigger
        )

    async def async_set_inapp_water_alarm_trigger(
            self, inAppWaterAlarmTrigger: WaterAlarmTrigger
    ):
        return await functional_channel_commands.set_inapp_water_alarm_trigger_async(
            self._connection, self.device.id, self.index, str(inAppWaterAlarmTrigger)
        )

    def set_siren_water_alarm_trigger(self, sirenWaterAlarmTrigger: WaterAlarmTrigger):
        return self._run_non_async(self.async_set_siren_water_alarm_trigger, sirenWaterAlarmTrigger)

    async def async_set_siren_water_alarm_trigger(
            self, sirenWaterAlarmTrigger: WaterAlarmTrigger
    ):
        LOGGER.warning(
            "set_siren_water_alarm_trigger is currently not available in the HMIP App. It might not be available in the cloud yet"
        )
        data = {
            "channelIndex": self.index,
            "deviceId": self.device.id,
            "sirenWaterAlarmTrigger": str(sirenWaterAlarmTrigger),
        }
        return await self._rest_call_async(
            "device/configuration/setSirenWaterAlarmTrigger", data
        )


class AccessControllerChannel(DeviceBaseChannel):
    """this is the representative of the ACCESS_CONTROLLER_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.dutyCycleLevel = 0.0
        self.accessPointPriority = 0
        self.signalBrightness = 0
        self.filteredMulticastRoutingEnabled = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("dutyCycleLevel", js)
        self.set_attr_from_dict("accessPointPriority", js)
        self.set_attr_from_dict("signalBrightness", js)
        self.set_attr_from_dict("filteredMulticastRoutingEnabled", js)


class DeviceSabotageChannel(DeviceBaseChannel):
    """this is the representative of the DEVICE_SABOTAGE channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.sabotage = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.sabotage = js["sabotage"]


class DeviceIncorrectPositionedChannel(DeviceBaseChannel):
    """this is the representative of the DEVICE_INCORRECT_POSITIONED channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.incorrectPositioned = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.incorrectPositioned = js["incorrectPositioned"]


class DevicePermanentFullRxChannel(DeviceBaseChannel):
    """this is the representative of the DEVICE_PERMANENT_FULL_RX channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.permanentFullRx = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.permanentFullRx = js["permanentFullRx"]


class AccessAuthorizationChannel(FunctionalChannel):
    """this represents ACCESS_AUTHORIZATION_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.authorized = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.authorized = js["authorized"]

    def pull_latch(self, pin: str | None = None):
        """Trigger the latch via this access-authorization channel.

        Only meaningful for channels with role ``DOOR_OPENER_ACTUATOR``.
        See :func:`homematicip.commands.functional_channel_commands.pull_latch_async`.
        """
        return self._run_non_async(lambda: self.async_pull_latch(pin))

    async def async_pull_latch(self, pin: str | None = None):
        return await functional_channel_commands.pull_latch_async(
            self._connection, self.device.id, self.index, pin
        )


class HeatingThermostatChannel(FunctionalChannel):
    """this is the representative of the HEATING_THERMOSTAT_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float: the offset temperature for the thermostat (+/- 3.5)
        self.temperatureOffset = 0.0
        #:float: the current position of the valve 0.0 = closed, 1.0 max opened
        self.valvePosition = 0.0
        #:ValveState: the current state of the valve
        self.valveState = ValveState.ERROR_POSITION
        #:float: the current temperature which should be reached in the room
        self.setPointTemperature = 0.0
        #:float: the current measured temperature at the valve
        self.valveActualTemperature = 0.0
        #:bool: must the adaption re-run?
        self.automaticValveAdaptionNeeded = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.temperatureOffset = js["temperatureOffset"]
        self.valvePosition = js["valvePosition"]
        self.valveState = ValveState.from_str(js["valveState"])
        self.setPointTemperature = js["setPointTemperature"]
        self.valveActualTemperature = js["valveActualTemperature"]


class ShutterContactChannel(FunctionalChannel):
    """this is the representative of the SHUTTER_CONTACT_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.windowState = WindowState.CLOSED
        self.eventDelay = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.windowState = WindowState.from_str(js["windowState"])
        self.eventDelay = js["eventDelay"]


class RotaryHandleChannel(ShutterContactChannel):
    """this is the representative of the ROTARY_HANDLE_CHANNEL channel"""


class ContactInterfaceChannel(ShutterContactChannel):
    """this is the representative of the CONTACT_INTERFACE_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.alarmContactType = AlarmContactType.WINDOW_DOOR_CONTACT
        self.contactType = ContactType.NORMALLY_CLOSE

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.alarmContactType = AlarmContactType.from_str(js["alarmContactType"])
        self.contactType = ContactType.from_str(js["contactType"])


class ClimateSensorChannel(FunctionalChannel):
    """this is the representative of the CLIMATE_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.actualTemperature = 0
        self.humidity = 0
        self.vaporAmount = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.actualTemperature = js["actualTemperature"]
        self.humidity = js["humidity"]
        self.vaporAmount = js["vaporAmount"]


class DoorLockSensorChannel(FunctionalChannel):
    """This respresents of the DoorLockSensorChannel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.doorLockDirection = False
        self.doorLockNeutralPosition = False
        self.doorLockTurns = False
        self.lockState = LockState.UNLOCKED

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.doorLockDirection = js["doorLockDirection"]
        self.doorLockNeutralPosition = js["doorLockNeutralPosition"]
        self.doorLockTurns = js["doorLockTurns"]
        self.lockState = LockState.from_str(js["lockState"])


class WallMountedThermostatWithoutDisplayChannel(ClimateSensorChannel):
    """this is the representative of the WALL_MOUNTED_THERMOSTAT_WITHOUT_DISPLAY_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.temperatureOffset = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.temperatureOffset = js["temperatureOffset"]


class AnalogRoomControlChannel(FunctionalChannel):
    """this is the representative of the ANALOG_ROOM_CONTROL_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.actualTemperature = 0
        self.setPointTemperature = 0
        self.temperatureOffset = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("actualTemperature", js)
        self.set_attr_from_dict("setPointTemperature", js)
        self.set_attr_from_dict("temperatureOffset", js)


class SmokeDetectorChannel(FunctionalChannel):
    """this is the representative of the SMOKE_DETECTOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.smokeDetectorAlarmType = SmokeDetectorAlarmType.IDLE_OFF
        self.chamberDegraded: bool = False
        self.dirtLevel: float = 0.0
        self.smokeDetectorGroupAssignment: list = []
        self.smokeEventRepeatingActive: bool = False
        self.lastSmokeAlarmTimestamp: int | None = None
        self.lastSmokeTestTimestamp: int | None = None
        self.smokeAlarmCounter: int | None = None
        self.smokeTestCounter: int | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.smokeDetectorAlarmType = SmokeDetectorAlarmType.from_str(
            js["smokeDetectorAlarmType"]
        )
        self.set_attr_from_dict("chamberDegraded", js)
        self.set_attr_from_dict("dirtLevel", js)
        self.set_attr_from_dict("smokeDetectorGroupAssignment", js)
        self.set_attr_from_dict("smokeEventRepeatingActive", js)
        self.set_attr_from_dict("lastSmokeAlarmTimestamp", js)
        self.set_attr_from_dict("lastSmokeTestTimestamp", js)
        self.set_attr_from_dict("smokeAlarmCounter", js)
        self.set_attr_from_dict("smokeTestCounter", js)


class DeviceGlobalPumpControlChannel(DeviceBaseChannel):
    """this is the representative of the DEVICE_GLOBAL_PUMP_CONTROL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.globalPumpControl = False
        self.heatingValveType = HeatingValveType.NORMALLY_CLOSE
        self.heatingLoadType = HeatingLoadType.LOAD_BALANCING
        self.frostProtectionTemperature = 0.0
        self.heatingEmergencyValue = 0.0
        self.valveProtectionDuration = 0
        self.valveProtectionSwitchingInterval = 20
        self.coolingEmergencyValue = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.globalPumpControl = js["globalPumpControl"]
        self.heatingValveType = HeatingValveType.from_str(js["heatingValveType"])
        self.heatingLoadType = HeatingLoadType.from_str(js["heatingLoadType"])
        self.coolingEmergencyValue = js["coolingEmergencyValue"]

        self.frostProtectionTemperature = js["frostProtectionTemperature"]
        self.heatingEmergencyValue = js["heatingEmergencyValue"]
        self.valveProtectionDuration = js["valveProtectionDuration"]
        self.valveProtectionSwitchingInterval = js["valveProtectionSwitchingInterval"]


class MotionDetectionChannel(FunctionalChannel):
    """this is the representative of the MOTION_DETECTION_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.currentIllumination = None
        self.motionDetected = None
        self.illumination = None
        self.motionBufferActive = False
        self.motionDetected = False
        self.motionDetectionSendInterval = MotionDetectionSendInterval.SECONDS_30
        self.motionSensorZoneSensitivityMap: dict[str, int] = {}
        self.motionSensorZones: str | None = None
        self.numberOfBrightnessMeasurements = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.motionDetected = js["motionDetected"]
        self.illumination = js["illumination"]
        self.motionBufferActive = js["motionBufferActive"]
        self.motionDetected = js["motionDetected"]
        self.motionDetectionSendInterval = MotionDetectionSendInterval.from_str(
            js["motionDetectionSendInterval"]
        )
        self.numberOfBrightnessMeasurements = js["numberOfBrightnessMeasurements"]
        self.currentIllumination = js["currentIllumination"]


class PresenceDetectionChannel(FunctionalChannel):
    """this is the representative of the PRESENCE_DETECTION_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.presenceDetected = False
        self.currentIllumination = None
        self.illumination = 0
        self.motionBufferActive = False
        self.motionDetectionSendInterval = MotionDetectionSendInterval.SECONDS_30
        self.numberOfBrightnessMeasurements = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.presenceDetected = js["presenceDetected"]
        self.currentIllumination = js["currentIllumination"]
        self.illumination = js["illumination"]
        self.motionBufferActive = js["motionBufferActive"]
        self.motionDetectionSendInterval = MotionDetectionSendInterval.from_str(
            js["motionDetectionSendInterval"]
        )
        self.set_attr_from_dict("motionSensorZoneSensitivityMap", js)
        self.set_attr_from_dict("motionSensorZones", js)
        self.numberOfBrightnessMeasurements = js["numberOfBrightnessMeasurements"]


class MultiModeInputBlindChannel(BlindChannel):
    """this is the representative of the MULTI_MODE_INPUT_BLIND_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.binaryBehaviorType = BinaryBehaviorType.NORMALLY_CLOSE
        self.multiModeInputMode = MultiModeInputMode.KEY_BEHAVIOR
        self.favoritePrimaryShadingPosition = 0.0
        self.favoriteSecondaryShadingPosition = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.binaryBehaviorType = BinaryBehaviorType.from_str(js["binaryBehaviorType"])
        self.multiModeInputMode = MultiModeInputMode.from_str(js["multiModeInputMode"])
        self.favoritePrimaryShadingPosition = js["favoritePrimaryShadingPosition"]
        self.favoriteSecondaryShadingPosition = js["favoriteSecondaryShadingPosition"]


class WeatherSensorChannel(FunctionalChannel):
    """this is the representative of the WEATHER_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.actualTemperature = 0
        self.humidity = 0
        self.vaporAmount = 0.0
        self.illumination = 0
        self.illuminationThresholdSunshine = 0
        self.storm = False
        self.sunshine = False
        self.todaySunshineDuration = 0
        self.totalSunshineDuration = 0
        self.windSpeed = 0
        self.windValueType = WindValueType.AVERAGE_VALUE
        self.yesterdaySunshineDuration = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.actualTemperature = js["actualTemperature"]
        self.humidity = js["humidity"]
        self.illumination = js["illumination"]
        self.illuminationThresholdSunshine = js["illuminationThresholdSunshine"]
        self.storm = js["storm"]
        self.sunshine = js["sunshine"]
        self.todaySunshineDuration = js["todaySunshineDuration"]
        self.totalSunshineDuration = js["totalSunshineDuration"]
        self.windSpeed = js["windSpeed"]
        self.windValueType = WindValueType.from_str(js["windValueType"])
        self.yesterdaySunshineDuration = js["yesterdaySunshineDuration"]
        self.vaporAmount = js["vaporAmount"]


class WeatherSensorPlusChannel(WeatherSensorChannel):
    """this is the representative of the WEATHER_SENSOR_PLUS_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.raining = False
        self.todayRainCounter = 0
        self.totalRainCounter = 0
        self.yesterdayRainCounter = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.raining = js["raining"]
        self.todayRainCounter = js["todayRainCounter"]
        self.totalRainCounter = js["totalRainCounter"]
        self.yesterdayRainCounter = js["yesterdayRainCounter"]


class WeatherSensorProChannel(WeatherSensorPlusChannel):
    """this is the representative of the WEATHER_SENSOR_PRO_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.weathervaneAlignmentNeeded = False
        self.windDirection = 0
        self.windDirectionVariation = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.weathervaneAlignmentNeeded = js["weathervaneAlignmentNeeded"]
        self.windDirection = js["windDirection"]
        self.windDirectionVariation = js["windDirectionVariation"]


class SingleKeyChannel(FunctionalChannel):
    """this is the representative of the SINGLE_KEY_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.acousticSendStateEnabled = None
        self.actionParameter = None
        self.doorBellSensorEventTimestamp = None
        self.doublePressTime = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("acousticSendStateEnabled", js)
        self.set_attr_from_dict("actionParameter", js)
        self.set_attr_from_dict("doorBellSensorEventTimestamp", js)
        self.set_attr_from_dict("doublePressTime", js)


class RotaryWheelChannel(FunctionalChannel):
    """this is the representative of the ROTARY_WHEEL_CHANNEL channel.

    HmIP-WRCR exposes two ROTARY_WHEEL_CHANNEL instances, one per
    rotation direction (CLOCK_WISE / COUNTER_CLOCK_WISE).
    """

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.rotationDirection = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("rotationDirection", js)


class AlarmSirenChannel(FunctionalChannel):
    """this is the representative of the ALARM_SIREN_CHANNEL channel"""


class FloorTeminalBlockChannel(FunctionalChannel):
    """this is the representative of the FLOOR_TERMINAL_BLOCK_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.valvePosition = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        if "valvePosition" in js:
            self.set_attr_from_dict("valvePosition", js)


class FloorTerminalBlockLocalPumpChannel(FunctionalChannel):
    """this is the representative of the FLOOR_TERMINAL_BLOCK_LOCAL_PUMP_CHANNEL  channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.pumpFollowUpTime = 0
        self.pumpLeadTime = 0
        self.pumpProtectionDuration = 0
        self.pumpProtectionSwitchingInterval = 20
        self.valvePosition = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.pumpFollowUpTime = js["pumpFollowUpTime"]
        self.pumpLeadTime = js["pumpLeadTime"]
        self.pumpProtectionDuration = js["pumpProtectionDuration"]
        self.pumpProtectionSwitchingInterval = js["pumpProtectionSwitchingInterval"]
        if "valvePosition" in js:
            self.set_attr_from_dict("valvePosition", js)


class HeatDemandChannel(FunctionalChannel):
    """this is the representative of the HEAT_DEMAND_CHANNEL channel"""


class DehumidifierDemandChannel(FunctionalChannel):
    """this is the representative of the DEHUMIDIFIER_DEMAND_CHANNEL channel"""


class PassageDetectorChannel(FunctionalChannel):
    """this is the representative of the PASSAGE_DETECTOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.leftCounter = 0
        self.leftRightCounterDelta = 0
        self.passageBlindtime = 0.0
        self.passageDirection = PassageDirection.RIGHT
        self.passageSensorSensitivity = 0.0
        self.passageTimeout = 0.0
        self.rightCounter = 0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.leftCounter = js["leftCounter"]
        self.leftRightCounterDelta = js["leftRightCounterDelta"]
        self.passageBlindtime = js["passageBlindtime"]
        self.passageDirection = PassageDirection.from_str(js["passageDirection"])
        self.passageSensorSensitivity = js["passageSensorSensitivity"]
        self.passageTimeout = js["passageTimeout"]
        self.rightCounter = js["rightCounter"]


class InternalSwitchChannel(FunctionalChannel):
    """this is the representative of the INTERNAL_SWITCH_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.frostProtectionTemperature = 0
        self.heatingValveType = HeatingValveType.NORMALLY_CLOSE
        self.internalSwitchOutputEnabled = False
        self.valveProtectionDuration = 0
        self.valveProtectionSwitchingInterval = 0
        self.valvePosition: float | None = None
        self.climateControlType: str | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.frostProtectionTemperature = js["frostProtectionTemperature"]
        self.heatingValveType = HeatingValveType.from_str(js["heatingValveType"])
        self.internalSwitchOutputEnabled = js["internalSwitchOutputEnabled"]
        self.valveProtectionDuration = js["valveProtectionDuration"]
        self.valveProtectionSwitchingInterval = js["valveProtectionSwitchingInterval"]
        self.set_attr_from_dict("valvePosition", js)
        self.set_attr_from_dict("climateControlType", js)

    def __str__(self):
        return f"{super().__str__()} frostProtectionTemperature({self.frostProtectionTemperature}) heatingValveType({self.heatingValveType}) internalSwitchOutputEnabled({self.internalSwitchOutputEnabled}) valveProtectionDuration({self.valveProtectionDuration}) valveProtectionSwitchingInterval({self.valveProtectionSwitchingInterval}) valvePosition({self.valvePosition}) climateControlType({self.climateControlType})"


class LightSensorChannel(FunctionalChannel):
    """this is the representative of the LIGHT_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float:the average illumination value
        self.averageIllumination = 0.0
        #:float:the current illumination value
        self.currentIllumination = 0.0
        #:float:the highest illumination value
        self.highestIllumination = 0.0
        #:float:the lowest illumination value
        self.lowestIllumination = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.averageIllumination = js["averageIllumination"]
        self.currentIllumination = js["currentIllumination"]
        self.highestIllumination = js["highestIllumination"]
        self.lowestIllumination = js["lowestIllumination"]


class GenericInputChannel(FunctionalChannel):
    """this is the representative of the GENERIC_INPUT_CHANNEL channel"""


class AnalogOutputChannel(FunctionalChannel):
    """this is the representative of the ANALOG_OUTPUT_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float:the analog output level (Volt?)
        self.analogOutputLevel = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.analogOutputLevel = js["analogOutputLevel"]


class DeviceRechargeableWithSabotage(DeviceSabotageChannel):
    """this is the representative of the DEVICE_RECHARGEABLE_WITH_SABOTAGE channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:bool:is the battery in a bad condition
        self.badBatteryHealth = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("badBatteryHealth", js)


class FloorTerminalBlockMechanicChannel(FunctionalChannel):
    """this is the representative of the class FLOOR_TERMINAL_BLOCK_MECHANIC_CHANNEL(FunctionalChannel) channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:ValveState:the current valve state
        self.valveState = ValveState.ADAPTION_DONE
        self.valvePosition = 0.0
        self.dewPointAlarmActive = False
        self.emergencyOperationActive = False
        self.externalClockActive = False
        self.frostProtectionActive = False
        self.humidityLimiterAlarm = False
        self.humidityLimiterPreAlarm = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("valveState", js, ValveState)
        if "valvePosition" in js:
            self.set_attr_from_dict("valvePosition", js)
        self.set_attr_from_dict("dewPointAlarmActive", js)
        self.set_attr_from_dict("emergencyOperationActive", js)
        self.set_attr_from_dict("externalClockActive", js)
        self.set_attr_from_dict("frostProtectionActive", js)
        self.set_attr_from_dict("humidityLimiterAlarm", js)
        self.set_attr_from_dict("humidityLimiterPreAlarm", js)


class ChangeOverChannel(FunctionalChannel):
    """this is the representative of the CHANGE_OVER_CHANNEL channel"""


class MainsFailureChannel(FunctionalChannel):
    """this is the representative of the MAINS_FAILURE_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.powerMainsFailure = False
        self.genericAlarmSignal = AlarmSignalType.NO_ALARM

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("powerMainsFailure", js)
        self.set_attr_from_dict("genericAlarmSignal", js, AlarmSignalType)


class UniversalActuatorChannel(FunctionalChannel):
    """this is the representative of the UniversalActuatorChannel UNIVERSAL_ACTUATOR_CHANNEL"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.dimLevel = 0.0
        self.on = True
        self.profileMode = None  # String "AUTOMATIC",
        self.relayMode = None  # "RELAY_INACTIVE"
        self.userDesiredProfileMode = None  # "AUTOMATIC"
        self.ventilationLevel = 0.0  # 0.35,
        self.ventilationState = None  # "VENTILATION"

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.dimLevel = js["dimLevel"]
        self.on = js["on"]
        self.profileMode = js["profileMode"]
        self.relayMode = js["relayMode"]
        self.userDesiredProfileMode = js["userDesiredProfileMode"]
        self.ventilationLevel = js["ventilationLevel"]
        self.ventilationState = js["ventilationState"]

    def set_ventilation_level(self, ventilationLevel=0.0):
        return self._run_non_async(self.async_set_ventilation_level, ventilationLevel)

    async def async_set_ventilation_level(self, ventilationLevel=0.0):
        return await functional_channel_commands.set_ventilation_level_async(
            self._connection, self.device.id, self.index, ventilationLevel
        )

    def set_ventilation_state(self, ventilationState="VENTILATION"):
        return self._run_non_async(self.async_set_ventilation_state, ventilationState)

    async def async_set_ventilation_state(self, ventilationState="VENTILATION"):
        return await functional_channel_commands.set_ventilation_state_async(
            self._connection, self.device.id, self.index, ventilationState
        )

    def __str__(self):
        return f"{super().__str__()} channelRole({self.channelRole}) dimLevel({self.dimLevel}) ventilationLevel({self.ventilationLevel}) ventilationState({self.ventilationState}) on({self.on}) profileMode({self.profileMode}) relayMode({self.relayMode})"


class RainDetectionChannel(FunctionalChannel):
    """this is the representative of the TILT_VIBRATION_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float:
        self.rainSensorSensitivity = 0
        #:bool:
        self.raining = False

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("rainSensorSensitivity", js)
        self.set_attr_from_dict("raining", js)


class TemperatureDifferenceSensor2Channel(FunctionalChannel):
    """this is the representative of the TEMPERATURE_SENSOR_2_EXTERNAL_DELTA_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float:
        self.temperatureExternalDelta = 0.0
        #:float:
        self.temperatureExternalOne = 0.0
        #:float:
        self.temperatureExternalTwo = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("temperatureExternalDelta", js)
        self.set_attr_from_dict("temperatureExternalOne", js)
        self.set_attr_from_dict("temperatureExternalTwo", js)


class TemperatureSensorChannel(FunctionalChannel):
    """this is the representative of the TEMPERATURE_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        #:float:
        self.actualTemperature = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("actualTemperature", js)


class ExternalBaseChannel(FunctionalChannel):
    """this represents the EXTERNAL_BASE_CHANNEL function-channel for external devices"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.unreach = None
        self.lowBat = None
        self.sabotage = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("unreach", js)
        self.set_attr_from_dict("lowBat", js)
        self.set_attr_from_dict("sabotage", js)


class ExternalHmipCameraChannel(FunctionalChannel):
    """this represents the EXTERNAL_HMIP_CAMERA_CHANNEL of the HmIP-CO, HmIP-CODB-A and HmIP-COL"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.motionDetected = None
        self.motionDetectedByCamera = None
        self.humanDetected = None
        self.noiseDetected = None
        self.doorBellSensorEventTimestamp = None
        self.enabledCameraEventPushNotificationTypes = []

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("motionDetected", js)
        self.set_attr_from_dict("motionDetectedByCamera", js)
        self.set_attr_from_dict("humanDetected", js)
        self.set_attr_from_dict("noiseDetected", js)
        self.set_attr_from_dict("doorBellSensorEventTimestamp", js)
        self.set_attr_from_dict("enabledCameraEventPushNotificationTypes", js)


class ExternalUniversalLightChannel(FunctionalChannel):
    """this represents the EXTERNAL_UNIVERSAL_LIGHT_CHANNEL function-channel for external devices"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.colorTemperature = 0
        self.dimLevel = 0.0
        self.hue = None
        self.maximumColorTemperature = 0
        self.minimalColorTemperature = 0
        self.on = None
        self.saturationLevel = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("colorTemperature", js)
        self.set_attr_from_dict("dimLevel", js)
        self.set_attr_from_dict("hue", js)
        self.set_attr_from_dict("maximumColorTemperature", js)
        self.set_attr_from_dict("minimalColorTemperature", js)
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("saturationLevel", js)

    async def set_dim_level_async(self, dim_level: float):
        """Set the dim level of the light channel."""
        return await functional_channel_commands.set_dim_level_async(
            self._connection, self.device.id, self.index, dim_level
        )

    async def set_dim_level_with_time_async(self, dimLevel: float, on_time: int, ramp_time: int):
        """Set the dim level of the light channel with a specified time."""
        return await functional_channel_commands.set_dim_level_with_time_async(
            self._connection, self.device.id, self.index, dimLevel, on_time, ramp_time
        )


class OpticalSignalChannel(FunctionalChannel):
    """this class represents the OPTICAL_SIGNAL_CHANNEL"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.dimLevel = -1
        self.on = None
        self.opticalSignalBehaviour = None
        self.powerUpSwitchState = None
        self.profileMode = None
        self.simpleRGBColorState = None
        self.profileMode = None
        self.userDesiredProfileMode = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("dimLevel", js)
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("opticalSignalBehaviour", js, OpticalSignalBehaviour)
        self.set_attr_from_dict("powerUpSwitchState", js)
        self.set_attr_from_dict("profileMode", js)
        self.simpleRGBColorState = RGBColorState.from_str(js["simpleRGBColorState"])
        self.set_attr_from_dict("userDesiredProfileMode", js)

    def __str__(self):
        return f"{super().__str__()} dimLevel({self.dimLevel}) on({self.on}) opticalSignalBehaviour({self.opticalSignalBehaviour}) powerUpSwitchState({self.powerUpSwitchState}) profileMode({self.profileMode}) simpleRGBColorState({self.simpleRGBColorState}) userDesiredProfileMode({self.userDesiredProfileMode})"

    def set_optical_signal(
            self,
            opticalSignalBehaviour: OpticalSignalBehaviour,
            rgb: RGBColorState,
            dimLevel: float | None = None,
    ):
        return self._run_non_async(self.async_set_optical_signal, opticalSignalBehaviour, rgb, dimLevel)

    async def async_set_optical_signal(
            self,
            opticalSignalBehaviour: OpticalSignalBehaviour,
            rgb: RGBColorState,
            dimLevel: float | None = None,
    ):
        """sets the signal type for the led

        Args:
            opticalSignalBehaviour(OpticalSignalBehaviour): LED signal behaviour
            rgb(RGBColorState): Color
            dimLevel(float): the current dim level when omitted

        Returns:
            Result of the _restCall
        """
        if dimLevel is None:
            dimLevel = self.dimLevel

        return await functional_channel_commands.set_optical_signal_async(
            self._connection, self.device.id, self.index, str(opticalSignalBehaviour), str(rgb), dimLevel
        )


class CarbonDioxideSensorChannel(FunctionalChannel):
    """Representation of the CarbonDioxideSensorChannel Channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.actualTemperature = None
        self.carbonDioxideConcentration = None
        self.carbonDioxideVisualisationEnabled = None
        self.humidity = None
        self.vaporAmount = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("actualTemperature", js)
        self.set_attr_from_dict("carbonDioxideConcentration", js)
        self.set_attr_from_dict("carbonDioxideVisualisationEnabled", js)
        self.set_attr_from_dict("humidity", js)
        self.set_attr_from_dict("vaporAmount", js)


class ParticulateMatterSensorChannel(FunctionalChannel):
    """Representation of the PARTICULATE_MATTER_SENSOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.actualTemperature = None
        self.humidity = None
        self.airQualityIndexTen = None
        self.airQualityIndexTwoPointFive = None
        self.particulateMassConcentrationOne = None
        self.particulateMassConcentrationOneAverage = None
        self.particulateMassConcentrationTen = None
        self.particulateMassConcentrationTenAverage = None
        self.particulateMassConcentrationTwoPointFive = None
        self.particulateMassConcentrationTwoPointFiveAverage = None
        self.particulateNumberConcentrationOne = None
        self.particulateNumberConcentrationTen = None
        self.particulateNumberConcentrationTwoPointFive = None
        self.particulateTypicalSize = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("actualTemperature", js)
        self.set_attr_from_dict("humidity", js)
        self.set_attr_from_dict("airQualityIndexTen", js)
        self.set_attr_from_dict("airQualityIndexTwoPointFive", js)
        self.set_attr_from_dict("particulateMassConcentrationOne", js)
        self.set_attr_from_dict("particulateMassConcentrationOneAverage", js)
        self.set_attr_from_dict("particulateMassConcentrationTen", js)
        self.set_attr_from_dict("particulateMassConcentrationTenAverage", js)
        self.set_attr_from_dict("particulateMassConcentrationTwoPointFive", js)
        self.set_attr_from_dict("particulateMassConcentrationTwoPointFiveAverage", js)
        self.set_attr_from_dict("particulateNumberConcentrationOne", js)
        self.set_attr_from_dict("particulateNumberConcentrationTen", js)
        self.set_attr_from_dict("particulateNumberConcentrationTwoPointFive", js)
        self.set_attr_from_dict("particulateTypicalSize", js)


class AccessControllerWiredChannel(DeviceBaseChannel):
    """this is the representative of the ACCESS_CONTROLLER_WIRED_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.accessPointPriority = None
        self.busConfigMismatch = None
        self.busMode = None
        self.controlsMountingOrientation = None
        self.deviceCommunicationError = None
        self.deviceDriveError = None
        self.deviceDriveModeError = None
        self.deviceOperationMode = None
        self.devicePowerFailureDetected = None
        self.displayContrast = None
        self.index = None
        self.label = None
        self.lockJammed = None
        self.mountingOrientation = None
        self.multicastRoutingEnabled = None
        self.particulateMatterSensorCommunicationError = None
        self.particulateMatterSensorError = None
        self.powerShortCircuit = None
        self.powerSupplyCurrent = None
        self.profilePeriodLimitReached = None
        self.shortCircuitDataLine = None
        self.signalBrightness = 0.0

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.set_attr_from_dict("accessPointPriority", js)
        self.set_attr_from_dict("busConfigMismatch", js)
        self.set_attr_from_dict("busMode", js)
        self.set_attr_from_dict("controlsMountingOrientation", js)
        self.set_attr_from_dict("deviceCommunicationError", js)
        self.set_attr_from_dict("deviceDriveError", js)
        self.set_attr_from_dict("deviceDriveModeError", js)
        self.set_attr_from_dict("deviceOperationMode", js)
        self.set_attr_from_dict("devicePowerFailureDetected", js)
        self.set_attr_from_dict("displayContrast", js)
        self.set_attr_from_dict("index", js)
        self.set_attr_from_dict("label", js)
        self.set_attr_from_dict("lockJammed", js)
        self.set_attr_from_dict("mountingOrientation", js)
        self.set_attr_from_dict("multicastRoutingEnabled", js)
        self.set_attr_from_dict("particulateMatterSensorCommunicationError", js)
        self.set_attr_from_dict("particulateMatterSensorError", js)
        self.set_attr_from_dict("powerShortCircuit", js)
        self.set_attr_from_dict("powerSupplyCurrent", js)
        self.set_attr_from_dict("profilePeriodLimitReached", js)
        self.set_attr_from_dict("shortCircuitDataLine", js)
        self.set_attr_from_dict("signalBrightness", js)


class OpticalSignalGroupChannel(FunctionalChannel):
    """this class represents the OPTICAL_SIGNAL_GROUP_CHANNEL"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.dimLevel = -1
        self.on = None
        self.opticalSignalBehaviour = None
        self.powerUpSwitchState = None
        self.profileMode = None
        self.simpleRGBColorState = None
        self.profileMode = None
        self.userDesiredProfileMode = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("dimLevel", js)
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("opticalSignalBehaviour", js, OpticalSignalBehaviour)
        self.set_attr_from_dict("powerUpSwitchState", js)
        self.set_attr_from_dict("profileMode", js)
        self.simpleRGBColorState = RGBColorState.from_str(js["simpleRGBColorState"])
        self.set_attr_from_dict("userDesiredProfileMode", js)

    def __str__(self):
        return f"{super().__str__()} dimLevel({self.dimLevel}) on({self.on}) opticalSignalBehaviour({self.opticalSignalBehaviour}) powerUpSwitchState({self.powerUpSwitchState}) profileMode({self.profileMode}) simpleRGBColorState({self.simpleRGBColorState}) userDesiredProfileMode({self.userDesiredProfileMode})"


class UniversalLightChannel(FunctionalChannel):
    """Represents Universal Light Channel."""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.channelActive: bool = True
        self.colorTemperature: int = None
        self.controlGearFailure: str = None
        self.connectedDeviceUnreach: bool = None
        self.dim2WarmActive: bool = None
        self.dimLevel: float = None
        self.hardwareColorTemperatureColdWhite: int = None
        self.hardwareColorTemperatureWarmWhite: int = None
        self.hue: bool = None
        self.humanCentricLightActive: bool = None
        self.lampFailure: bool = None
        self.lightSceneId: int = None
        self.limitFailure: Any = None
        self.maximumColorTemperature: int = None
        self.minimalColorTemperature: int = None
        self.on: bool = None
        self.onMinLevel: float = None
        self.powerUpSwitchState: str = None
        self.profileMode: ProfileMode = None
        self.rampTime: int = None
        self.saturationLevel: float = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("channelActive", js)
        self.set_attr_from_dict("colorTemperature", js)
        self.set_attr_from_dict("controlGearFailure", js)
        self.set_attr_from_dict("connectedDeviceUnreach", js)
        self.set_attr_from_dict("dim2WarmActive", js)
        self.set_attr_from_dict("dimLevel", js)
        self.set_attr_from_dict("hardwareColorTemperatureColdWhite", js)
        self.set_attr_from_dict("hardwareColorTemperatureWarmWhite", js)
        self.set_attr_from_dict("hue", js)
        self.set_attr_from_dict("humanCentricLightActive", js)
        self.set_attr_from_dict("lampFailure", js)
        self.set_attr_from_dict("lightSceneId", js)
        self.set_attr_from_dict("limitFailure", js)
        self.set_attr_from_dict("maximumColorTemperature", js)
        self.set_attr_from_dict("minimalColorTemperature", js)
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("onMinLevel", js)
        self.set_attr_from_dict("powerUpSwitchState", js)
        self.set_attr_from_dict("profileMode", js, ProfileMode)
        self.set_attr_from_dict("rampTime", js)
        self.set_attr_from_dict("saturationLevel", js)

    async def set_dim_level_async(self, dim_level: float):
        """Set the dim level of the light channel."""
        return await functional_channel_commands.set_dim_level_async(
            self._connection, self.device.id, self.index, dim_level
        )

    async def set_dim_level_with_time_async(self, dim_level: float, on_time: int, ramp_time: int):
        """Set the dim level of the light channel with a specified time."""
        return await functional_channel_commands.set_dim_level_with_time_async(
            self._connection, self.device.id, self.index, dim_level, on_time, ramp_time
        )

    async def set_hue_saturation_dim_level_async(self, hue: int, saturation_level: float, dim_level: float):
        return await functional_channel_commands.set_hue_saturation_dim_level_async(
            self._connection, self.device.id, self.index, hue, saturation_level, dim_level
        )

    async def set_hue_saturation_dim_level_with_time_async(self, hue: int, saturation_level: float, dim_level: float,
                                                           on_time: float, ramp_time: float):
        return await functional_channel_commands.set_hue_saturation_dim_level_with_time_async(
            self._connection, self.device.id, self.index, hue, saturation_level, dim_level, on_time, ramp_time
        )

    async def set_color_temperature_dim_level_async(self, color_temperature: int, dim_level: float):
        return await functional_channel_commands.set_color_temperature_dim_level_async(
            self._connection, self.device.id, self.index, color_temperature, dim_level
        )

    async def set_color_temperature_dim_level_with_time_async(self, color_temperature: int, dim_level: float,
                                                              on_time: float, ramp_time: float):
        return await functional_channel_commands.set_color_temperature_dim_level_with_time_async(
            self._connection, self.device.id, self.index, color_temperature, dim_level, on_time, ramp_time
        )

    async def set_switch_state_async(self, on: bool):
        return await functional_channel_commands.set_switch_state_async(
            self._connection, self.device.id, self.index, on
        )

    async def start_light_scene_async(self, light_scene_id: int, dim_level: float | None = None):
        """Start a light scene."""
        if dim_level is None:
            dim_level = self.dimLevel
        return await functional_channel_commands.start_light_scene_async(
            self._connection, self.device.id, self.index, light_scene_id, dim_level
        )


class UniversalLightChannelGroup(UniversalLightChannel):
    """Universal-Light-Channel-Group."""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.channelSelections: list = []

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("channelSelections", js)


class CodeProtectedPrimaryActionChannel(FunctionalChannel):
    """this is the representative of the CODE_PROTECTED_PRIMARY_ACTION_CHANNEL channel (HmIP-WKP)"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.actionCodeConfigured: bool | None = None
        self.actionParameter: str | None = None
        self.authorized: bool | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("actionCodeConfigured", js)
        self.set_attr_from_dict("actionParameter", js)
        self.set_attr_from_dict("authorized", js)


class CodeProtectedSecondaryActionChannel(FunctionalChannel):
    """this is the representative of the CODE_PROTECTED_SECONDARY_ACTION_CHANNEL channel (HmIP-WKP)"""


class CodeProtectedSingleActionChannel(FunctionalChannel):
    """this is the representative of the CODE_PROTECTED_SINGLE_ACTION_CHANNEL channel (HmIP-FWI)"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.actionParameter: str | None = None
        self.authorized: bool | None = None
        self.codeSelections: list = []

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)

        self.set_attr_from_dict("actionParameter", js)
        self.set_attr_from_dict("authorized", js)
        self.set_attr_from_dict("codeSelections", js)


class WateringActuatorChannel(FunctionalChannel):
    """this is the representative of the WATERING_ACTUATOR_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.waterFlow: float | None = None
        self.waterVolume: float | None = None
        self.waterVolumeSinceOpen: float | None = None
        self.wateringActive: bool | None = None
        self.wateringOnTime: float | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.waterFlow = js.get("waterFlow")
        self.waterVolume = js.get("waterVolume")
        self.waterVolumeSinceOpen = js.get("waterVolumeSinceOpen")
        self.wateringActive = js.get("wateringActive")
        self.wateringOnTime = js.get("wateringOnTime")

    async def reset_water_volume_async(self):
        """Resets the water volume counter of the specified device."""
        return await functional_channel_commands.reset_water_volume_async(
            self._connection, self.device.id, self.index
        )

    async def set_watering_switch_state_async(self, on: bool):
        """Sets the watering switch state of the specified device."""
        return await functional_channel_commands.set_watering_switch_state_async(
            self._connection, self.device.id, self.index, on
        )

    async def set_watering_switch_state_with_time_async(self, on: bool, seconds: int):
        """Sets the watering switch state of the specified device with a specified time.

        :param on: True to turn on, False to turn off.
        :param seconds: The watering time in seconds.
        """
        return await functional_channel_commands.set_watering_switch_state_with_time_async(
            self._connection, self.device.id, self.index, on, seconds
        )

    async def toggle_watering_state_async(self):
        """Toggles the watering state of the specified device."""
        return await functional_channel_commands.toggle_watering_state_async(
            self._connection, self.device.id, self.index
        )


class WaterSupplyStopChannel(FunctionalChannel):
    """this is the representative of the WATER_SUPPLY_STOP_CHANNEL channel"""

    def __init__(self, device, connection):
        super().__init__(device, connection)

        self.canbusSensorUsages: list[str] | None = None
        self.externalSensorMode: str | None = None
        self.flushReminderInterval: int | None = None
        self.lastFlushReminderTimestamp: int | None = None
        self.lastFlushTimestamp: int | None = None
        self.processing: bool | None = None
        self.vacationEndTime: int | None = None
        self.vacationStartTime: int | None = None
        self.waterAlarmActive: bool | None = None
        self.waterAlarmGroupId: str | None = None
        self.waterFlow: float | None = None
        self.waterFlowDurationExceeded: bool | None = None
        self.waterFlowErrorDuration: int | None = None
        self.waterFlowErrorDurationAction: str | None = None
        self.waterFlowErrorThreshold: float | None = None
        self.waterFlowErrorThresholdAction: str | None = None
        self.waterFlowThresholdExceeded: bool | None = None
        self.waterPressure: float | None = None
        self.waterSupplyState: WaterSupplyState | None = None
        self.waterSupplyVacationModeActive: bool | None = None

    def from_json(self, js, groups: Iterable[Group]):
        super().from_json(js, groups)
        self.canbusSensorUsages = js.get("canbusSensorUsages")
        self.externalSensorMode = js.get("externalSensorMode")
        self.flushReminderInterval = js.get("flushReminderInterval")
        self.lastFlushReminderTimestamp = js.get("lastFlushReminderTimestamp")
        self.lastFlushTimestamp = js.get("lastFlushTimestamp")
        self.processing = js.get("processing")
        self.vacationEndTime = js.get("vacationEndTime")
        self.vacationStartTime = js.get("vacationStartTime")
        self.waterAlarmActive = js.get("waterAlarmActive")
        self.waterAlarmGroupId = js.get("waterAlarmGroupId")
        self.waterFlow = js.get("waterFlow")
        self.waterFlowDurationExceeded = js.get("waterFlowDurationExceeded")
        self.waterFlowErrorDuration = js.get("waterFlowErrorDuration")
        self.waterFlowErrorDurationAction = js.get("waterFlowErrorDurationAction")
        self.waterFlowErrorThreshold = js.get("waterFlowErrorThreshold")
        self.waterFlowErrorThresholdAction = js.get("waterFlowErrorThresholdAction")
        self.waterFlowThresholdExceeded = js.get("waterFlowThresholdExceeded")
        self.waterPressure = js.get("waterPressure")
        self.waterSupplyState = WaterSupplyState.from_str(js.get("waterSupplyState"))
        self.waterSupplyVacationModeActive = js.get("waterSupplyVacationModeActive")

    async def set_water_supply_state_async(self, state: WaterSupplyState):
        """Opens or closes the valve, FULL_OPENED or NO_WATERFLOW."""
        return await functional_channel_commands.set_water_supply_state_async(
            self._connection, self.device.id, self.index, str(state)
        )


class SoilMoistureSensorInterfaceChannel(FunctionalChannel):
    """This is the representative of the SOIL_MOISTURE_SENSOR_INTERFACE_CHANNEL channel."""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.measuringInterval: int | None = None
        self.soilMoisture: int | None = None
        self.soilMoistureMaximumReference: int | None = None
        self.soilMoistureMinimumReference: int | None = None
        self.soilMoistureNeutralMaximum: int | None = None
        self.soilMoistureNeutralMinimum: int | None = None
        self.soilMoistureRawValue: int | None = None
        self.soilTemperature: float | None = None
        self.soilTemperatureNeutralMaximum: float | None = None
        self.soilTemperatureNeutralMinimum: float | None = None

    def from_json(self, js, groups: Iterable[Group]):
        """Update the channel attributes from a JSON dictionary."""

        super().from_json(js, groups)
        self.measuringInterval = js.get("measuringInterval", self.measuringInterval)
        self.soilMoisture = js.get("soilMoisture", self.soilMoisture)
        self.soilMoistureMaximumReference = js.get("soilMoistureMaximumReference", self.soilMoistureMaximumReference)
        self.soilMoistureMinimumReference = js.get("soilMoistureMinimumReference", self.soilMoistureMinimumReference)
        self.soilMoistureNeutralMaximum = js.get("soilMoistureNeutralMaximum", self.soilMoistureNeutralMaximum)
        self.soilMoistureNeutralMinimum = js.get("soilMoistureNeutralMinimum", self.soilMoistureNeutralMinimum)
        self.soilMoistureRawValue = js.get("soilMoistureRawValue", self.soilMoistureRawValue)
        self.soilTemperature = js.get("soilTemperature", self.soilTemperature)
        self.soilTemperatureNeutralMaximum = js.get("soilTemperatureNeutralMaximum", self.soilTemperatureNeutralMaximum)
        self.soilTemperatureNeutralMinimum = js.get("soilTemperatureNeutralMinimum", self.soilTemperatureNeutralMinimum)


class NotificationMp3SoundChannel(FunctionalChannel):
    """This is the representative of the NOTIFICATION_MP3_SOUND_CHANNEL channel.

    This channel is used by combination signalling devices like the HmIP-MP3P
    which can play MP3 sounds and show optical signals for various alarm conditions.
    """

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.dimLevel: float = 0.0
        self.lightSoundNotificationSettings: dict = {}
        self.mp3ErrorState: str = "NO_ERROR"
        self.noSoundLowBat: bool = False
        self.on: bool = False
        self.opticalSignalBehaviour: str | None = None
        self.playingFileActive: bool = False
        self.profileMode: str = "AUTOMATIC"
        self.simpleRGBColorState: str = "BLACK"
        self.soundFile: str | None = None
        self.volumeLevel: float | None = None

    def from_json(self, js, groups: Iterable[Group]):
        """Update the channel attributes from a JSON dictionary."""
        super().from_json(js, groups)
        self.set_attr_from_dict("dimLevel", js)
        self.set_attr_from_dict("lightSoundNotificationSettings", js)
        self.set_attr_from_dict("mp3ErrorState", js)
        self.set_attr_from_dict("noSoundLowBat", js)
        self.set_attr_from_dict("on", js)
        self.set_attr_from_dict("opticalSignalBehaviour", js)
        self.set_attr_from_dict("playingFileActive", js)
        self.set_attr_from_dict("profileMode", js)
        self.set_attr_from_dict("simpleRGBColorState", js)
        self.set_attr_from_dict("soundFile", js)
        self.set_attr_from_dict("volumeLevel", js)

    async def set_rgb_dim_level_async(
        self,
        rgb_color_state: str,
        dim_level: float = 1.0
    ):
        """Set LED color and brightness.

        Args:
            rgb_color_state: The RGB color state from RGBColorState enum:
                BLACK, BLUE, GREEN, TURQUOISE, RED, PURPLE, YELLOW, WHITE
            dim_level: The dim/brightness level (0.0 to 1.0). Default 1.0.
        """
        return await functional_channel_commands.set_simple_rgb_color_dim_level_async(
            self._connection, self.device.id, self.index,
            rgb_color_state, dim_level
        )

    async def set_sound_file_volume_level_async(
        self,
        sound_file: str,
        volume_level: float = 1.0
    ):
        """Play specified sound file at given volume.

        Args:
            sound_file: The sound file to play. Possible values:
                INTERNAL_SOUNDFILE - Built-in system sound
                SOUNDFILE_001 through SOUNDFILE_252 - User sounds on SD card
                RANDOM_SOUNDFILE - Random selection
                DISABLE_ACOUSTIC_SIGNAL - Stop/no sound
            volume_level: The volume level (0.0 to 1.0). Default 1.0.
        """
        return await functional_channel_commands.set_sound_file_volume_level_async(
            self._connection, self.device.id, self.index,
            sound_file, volume_level
        )

    async def stop_sound_async(self):
        """Stop current sound playback by setting volume to 0."""
        return await self.set_sound_file_volume_level_async(
            "INTERNAL_SOUNDFILE", 0.0
        )

    async def turn_off_async(self):
        """Turn off both LED and sound."""
        return await self.set_rgb_dim_level_async("BLACK", 0.0)


class AirPressureSensorChannel(FunctionalChannel):
    """This is the representative of the AIR_PRESSURE_SENSOR_CHANNEL channel."""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.actualTemperature: float | None = None
        self.airPressure: float | None = None

    def from_json(self, js, groups: Iterable[Group]):
        """Update the channel attributes from a JSON dictionary."""
        super().from_json(js, groups)
        self.set_attr_from_dict("actualTemperature", js)
        self.set_attr_from_dict("airPressure", js)


class NumberValueSensorChannel(FunctionalChannel):
    """This is the representative of the NUMBER_VALUE_SENSOR_CHANNEL channel."""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.convertedValue: float | None = None
        self.decimalPlaces: int | None = None
        self.factor: float | None = None
        self.offset: float | None = None
        self.rawValue: float | None = None
        self.unit: str | None = None

    def from_json(self, js, groups: Iterable[Group]):
        """Update the channel attributes from a JSON dictionary."""
        super().from_json(js, groups)
        self.set_attr_from_dict("convertedValue", js)
        self.set_attr_from_dict("decimalPlaces", js)
        self.set_attr_from_dict("factor", js)
        self.set_attr_from_dict("offset", js)
        self.set_attr_from_dict("rawValue", js)
        self.set_attr_from_dict("unit", js)


class BaseWaterSensorChannel(FunctionalChannel):
    """This is the representative of the BASE_WATER_SENSOR_CHANNEL channel."""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.inAppWaterAlarmTrigger: WaterAlarmTrigger | None = None
        self.sirenWaterAlarmTrigger: WaterAlarmTrigger | None = None
        self.waterlevelDetected: bool | None = None

    def from_json(self, js, groups: Iterable[Group]):
        """Update the channel attributes from a JSON dictionary."""
        super().from_json(js, groups)
        self.set_attr_from_dict("inAppWaterAlarmTrigger", js, WaterAlarmTrigger)
        self.set_attr_from_dict("sirenWaterAlarmTrigger", js, WaterAlarmTrigger)
        self.set_attr_from_dict("waterlevelDetected", js)


class TubularDriveChannel(FunctionalChannel):
    """This is the representative of the TUBULAR_DRIVE_CHANNEL channel."""

    def __init__(self, device, connection):
        super().__init__(device, connection)
        self.bottomPositionSet: bool | None = None
        self.favoritePrimaryShadingPosition: float | None = None
        self.obstacleDetectedError: bool | None = None
        self.processing: bool | None = None
        self.profileMode: str | None = None
        self.shutterLevel: float | None = None
        self.topPositionSet: bool | None = None

    def from_json(self, js, groups: Iterable[Group]):
        """Update the channel attributes from a JSON dictionary."""
        super().from_json(js, groups)
        self.set_attr_from_dict("bottomPositionSet", js)
        self.set_attr_from_dict("favoritePrimaryShadingPosition", js)
        self.set_attr_from_dict("obstacleDetectedError", js)
        self.set_attr_from_dict("processing", js)
        self.set_attr_from_dict("profileMode", js)
        self.set_attr_from_dict("shutterLevel", js)
        self.set_attr_from_dict("topPositionSet", js)
