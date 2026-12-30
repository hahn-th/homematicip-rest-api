from unittest.mock import AsyncMock, Mock

import pytest
from homematicip_demo.helper import (
    no_ssl_verification,
)

from homematicip.base.channel_event import ChannelEvent
from homematicip.base.enums import ChannelEventTypes, FunctionalChannelType
from homematicip.base.functionalChannels import *
from homematicip.commands import functional_channel_commands
from homematicip.device import *
from homematicip.home import Home


def test_access_controller_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711A000000BAD0CAAAA", 0)
        assert isinstance(ch, AccessControllerChannel)
        assert ch.filteredMulticastRoutingEnabled == True


def test_acceleration_sensor_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000031", 1)
        assert isinstance(ch, AccelerationSensorChannel)

        assert ch.accelerationSensorEventFilterPeriod == 3.0
        assert ch.accelerationSensorMode == AccelerationSensorMode.FLAT_DECT
        assert (
                ch.accelerationSensorNeutralPosition
                == AccelerationSensorNeutralPosition.VERTICAL
        )
        assert (
                ch.accelerationSensorSensitivity
                == AccelerationSensorSensitivity.SENSOR_RANGE_4G
        )
        assert ch.accelerationSensorTriggerAngle == 45
        assert ch.notificationSoundTypeHighToLow == NotificationSoundType.SOUND_LONG
        assert ch.notificationSoundTypeLowToHigh == NotificationSoundType.SOUND_LONG

        ch.set_acceleration_sensor_event_filter_period(10.0)
        ch.set_acceleration_sensor_mode(AccelerationSensorMode.ANY_MOTION)
        ch.set_acceleration_sensor_neutral_position(
            AccelerationSensorNeutralPosition.HORIZONTAL
        )
        ch.set_acceleration_sensor_sensitivity(
            AccelerationSensorSensitivity.SENSOR_RANGE_2G
        )
        ch.set_acceleration_sensor_trigger_angle(30)
        ch.set_notification_sound_type(NotificationSoundType.SOUND_SHORT, True)
        ch.set_notification_sound_type(NotificationSoundType.SOUND_SHORT_SHORT, False)

        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000031", 1)
        assert ch.accelerationSensorEventFilterPeriod == 10.0
        assert ch.accelerationSensorMode == AccelerationSensorMode.ANY_MOTION
        assert (
                ch.accelerationSensorNeutralPosition
                == AccelerationSensorNeutralPosition.HORIZONTAL
        )
        assert (
                ch.accelerationSensorSensitivity
                == AccelerationSensorSensitivity.SENSOR_RANGE_2G
        )
        assert ch.accelerationSensorTriggerAngle == 30
        assert ch.notificationSoundTypeHighToLow == NotificationSoundType.SOUND_SHORT
        assert (
                ch.notificationSoundTypeLowToHigh == NotificationSoundType.SOUND_SHORT_SHORT
        )


def test_blind_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711BADCAFE000000001", 1)
        assert isinstance(ch, BlindChannel)
        assert ch.blindModeActive == True
        assert ch.bottomToTopReferenceTime == 41.0
        assert ch.changeOverDelay == 0.5
        assert ch.delayCompensationValue == 1.0
        assert ch.endpositionAutoDetectionEnabled == False
        assert ch.previousShutterLevel == None
        assert ch.previousSlatsLevel == None
        assert ch.selfCalibrationInProgress == None
        assert ch.shutterLevel == 1.0
        assert ch.slatsLevel == 1.0
        assert ch.slatsReferenceTime == 2.0
        assert ch.topToBottomReferenceTime == 41.0

        ch.set_shutter_level(0.5)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711BADCAFE000000001", 1)
        assert ch.shutterLevel == 0.5

        ch.set_slats_level(0.4, 0.6)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711BADCAFE000000001", 1)
        assert ch.shutterLevel == 0.6
        assert ch.slatsLevel == 0.4


def test_device_base_floor_heating_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000049", 0)
        assert isinstance(ch, DeviceBaseFloorHeatingChannel)

        assert ch.coolingEmergencyValue == 0
        assert ch.frostProtectionTemperature == 8.0
        assert ch.heatingEmergencyValue == 0.25
        assert ch.minimumFloorHeatingValvePosition == 0.0
        assert ch.temperatureOutOfRange == False
        assert ch.valveProtectionDuration == 5
        assert ch.valveProtectionSwitchingInterval == 14

        assert ch.minimumFloorHeatingValvePosition == 0.0
        ch.set_minimum_floor_heating_valve_position(0.2)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000049", 0)
        assert ch.minimumFloorHeatingValvePosition == 0.2


def test_internal_switch_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F71100000000000000WGT", 4)
        assert isinstance(ch, InternalSwitchChannel)
        assert ch.valvePosition == 1.0
        assert ch.climateControlType == "PWM_CONTROL"


def test_device_base_channel_identify(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110DIN_RAIL_SWITCH", 0)
        assert ch.identifySupported is True
        assert ch.set_identify().success

        ch = fake_home.search_channel("3014F7110000RAIN_SENSOR", 0)
        assert ch.identifySupported is False


def test_device_operation_lock_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000015", 0)
        assert isinstance(ch, DeviceOperationLockChannel)

        ch.set_operation_lock(False)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000015", 0)
        assert ch.operationLockActive is False

        ch.set_operation_lock(True)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000015", 0)
        assert ch.operationLockActive is True


def test_dimmer_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711AAAA000000000005", 1)
        assert isinstance(ch, DimmerChannel)
        assert ch.dimLevel == 0.0
        assert ch.on is False
        assert ch.dimmingMode == DimmingMode.REGULAR_DIMMING
        assert ch.rampTime == 0.0
        assert ch.dimLevelHighest == 0.995
        assert ch.dimLevelLowest == 0.05

        ch.set_dim_level(0.8)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711AAAA000000000005", 1)
        assert ch.dimLevel == 0.8


def test_backlight_channel(fake_home: Home):
    ch = fake_home.search_channel("3014F71100000000000000WGT", 2)
    assert isinstance(ch, DimmerChannel)
    assert ch.dimLevel == 1.0
    assert ch.on is True
    assert ch.dimmingMode is None
    assert ch.profileMode == "AUTOMATIC"
    assert ch.userDesiredProfileMode == "AUTOMATIC"


def test_input_quick_action_display_channel(fake_home: Home):
    ch = fake_home.search_channel("3014F71100000000000000WGT", 1)
    assert isinstance(ch, FunctionalChannel)
    assert ch.functionalChannelType == FunctionalChannelType.INPUT_QUICK_ACTION_DISPLAY_CHANNEL


def test_door_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F0000000000000FAF9B4", 1)
        assert isinstance(ch, DoorChannel)
        assert ch.doorState == DoorState.CLOSED

        ch.send_door_command(DoorCommand.OPEN)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F0000000000000FAF9B4", 1)

        assert ch.doorState == DoorState.OPEN


def test_door_lock_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000DLD", 1)
        assert isinstance(ch, DoorLockChannel)
        assert ch.lockState == LockState.LOCKED
        assert ch.motorState == MotorState.STOPPED

        ch.set_lock_state(LockState.OPEN)

        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000DLD", 1)
        assert ch.lockState == LockState.OPEN


def test_door_lock_pro_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000DLP", 1)
        assert isinstance(ch, DoorLockProChannel)
        # Inherited fields from DoorLockChannel
        assert ch.autoRelockDelay == 300.0
        assert ch.doorHandleType == "LEVER_HANDLE"
        assert ch.doorLockDirection == "RIGHT"
        assert ch.doorLockNeutralPosition == "VERTICAL"
        assert ch.doorLockTurns == 2
        assert ch.lockState == LockState.UNLOCKED
        assert ch.motorState == MotorState.STOPPED
        # DLP-specific fields
        assert ch.autoRelockEnabled is False
        assert ch.doorOpeningDirection == "INWARDS"
        assert ch.doorLockEndStopOffsetLocked == "ANGLE_RANGE_ONE"
        assert ch.doorLockEndStopOffsetOpen == "ANGLE_RANGE_TWO"
        assert ch.doorLockInputActionLongPress == "TOGGLE"
        assert ch.doorLockInputActionShortPress == "TOGGLE"
        assert ch.lockSilenceMode == "OFF"
        assert ch.lockStateChangeReason == "MOTOR"
        assert ch.sabotageAcceleration is False
        assert ch.sabotageBattery is False
        assert ch.sabotageMagneticField is False
        assert ch.sabotageVertical is False

        ch.set_lock_state(LockState.OPEN)

        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000DLP", 1)
        assert ch.lockState == LockState.OPEN


def test_door_lock_sensor_base_channel(fake_home: Home):
    ch = fake_home.search_channel("3014F7110000000000000DLP", 10)
    assert isinstance(ch, DoorLockSensorBaseChannel)
    assert ch.lockState == LockState.UNLOCKED


def test_magnetic_door_sensor_channel(fake_home: Home):
    ch = fake_home.search_channel("3014F7110000000000000DLP", 11)
    assert isinstance(ch, MagneticDoorSensorChannel)
    assert ch.eventDelay == 0


def test_energy_sensor_interface_channel(fake_home: Home):
    ch = fake_home.search_channel("3014F7110000000000000ESI", 1)

    assert isinstance(ch, EnergySensorInterfaceChannel)
    assert ch.connectedEnergySensorType == "ES_IEC"
    assert ch.energyCounterOne == 194.0
    assert ch.energyCounterOneType == "ENERGY_COUNTER_USAGE_HIGH_TARIFF"
    assert ch.energyCounterTwo == 0.0
    assert ch.energyCounterTwoType == "ENERGY_COUNTER_USAGE_LOW_TARIFF"
    assert ch.energyCounterThree == 3.0
    assert ch.energyCounterThreeType == "ENERGY_COUNTER_INPUT_SINGLE_TARIFF"
    assert ch.energyMeterRole == "GRID_CONNECTION_POINT"
    assert ch.gasVolume == None
    assert ch.gasVolumePerImpulse == 0.01
    assert ch.impulsesPerKWH == 10000
    assert ch.waterFlow == 0.0
    assert ch.waterVolume is None

    ch = fake_home.search_channel("3014F711000000000000ESI2", 1)
    assert isinstance(ch, EnergySensorInterfaceChannel)
    assert ch.connectedEnergySensorType == "ES_IEC"
    assert ch.energyCounterOne == 5272.2121
    assert ch.energyCounterOneType == "ENERGY_COUNTER_USAGE_HIGH_TARIFF"
    assert ch.energyCounterTwo == 3256.1887
    assert ch.energyCounterTwoType == "ENERGY_COUNTER_USAGE_LOW_TARIFF"
    assert ch.energyCounterThree == None
    assert ch.energyCounterThreeType == "UNKNOWN"
    assert ch.energyMeterRole is None
    assert ch.gasVolume == None
    assert ch.gasVolumePerImpulse == 0.01
    assert ch.impulsesPerKWH == 10000
    # payload from before the water fields existed
    assert ch.waterFlow is None
    assert ch.waterVolume is None


def test_energy_sensor_interface_inductive_channel(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000ESIIND")
    assert isinstance(d, EnergySensorsInterface)
    assert d.deviceType == DeviceType.ENERGY_SENSORS_INTERFACE_INDUCTIVE

    ch = d.functionalChannels[1]
    assert isinstance(ch, EnergySensorInterfaceInductiveChannel)
    assert ch.channelRole == "WATER_SENSOR"
    assert ch.waterFlow == 0.875
    assert ch.waterVolume == 3017.75
    assert ch.currentGasFlow == 0.875
    assert ch.gasVolume is None
    assert ch.gasVolumePerImpulse == 0.001
    assert ch.leakWarningActive is False
    assert ch.leakWarningDuration == 120
    assert ch.lastLeakWarningTimestamp is None
    assert ch.supportedOptionalFeatures["IOptionalFeatureWaterVolume"] is True
    assert "IOptionalFeatureGasVolume" not in ch.supportedOptionalFeatures


def test_base_water_sensor_channel(fake_home: Home):
    d = fake_home.search_device_by_id("3014F7110000000000000CWD")
    assert isinstance(d, Device)
    assert d.deviceType == DeviceType.WATER_SENSOR_COMPACT
    assert d.lowBat is False
    assert d.rssiDeviceValue == -78

    ch = d.functionalChannels[1]
    assert isinstance(ch, BaseWaterSensorChannel)
    assert ch.waterlevelDetected is False
    assert ch.inAppWaterAlarmTrigger == WaterAlarmTrigger.WATER_DETECTION
    assert ch.sirenWaterAlarmTrigger == WaterAlarmTrigger.WATER_DETECTION


def test_floor_terminal_block_mechanic_channel(fake_home: Home):
    ch = fake_home.search_channel("3014F7110000000000000049", 12)
    assert isinstance(ch, FloorTerminalBlockMechanicChannel)
    assert ch.valveState == ValveState.ADJUSTMENT_TOO_SMALL


def test_impulse_output_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000WGC", 2)
        assert isinstance(ch, ImpulseOutputChannel)
        assert ch.impulseDuration == 0.10000000149011612

        ch.send_start_impulse()
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000WGC", 2)


def test_notification_light_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711BSL0000000000050", 2)
        assert isinstance(ch, NotificationLightChannel)
        assert ch.dimLevel == 0.0
        assert ch.simpleRGBColorState == RGBColorState.RED

        ch.set_rgb_dim_level_with_time(RGBColorState.BLUE, 0.2, 10, 20)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711BSL0000000000050", 2)
        assert ch.dimLevel == 0.2
        assert ch.simpleRGBColorState == RGBColorState.BLUE

        ch.set_rgb_dim_level(RGBColorState.BLACK, 0.5)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711BSL0000000000050", 2)
        assert ch.dimLevel == 0.5
        assert ch.simpleRGBColorState == RGBColorState.BLACK


def test_notification_light_channel_v2(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711000000000000BSL2", 3)
        assert isinstance(ch, NotificationLightChannel)
        assert ch.dimLevel == 0.25
        assert ch.simpleRGBColorState == RGBColorState.GREEN
        assert ch.opticalSignalBehaviour == OpticalSignalBehaviour.BLINKING_MIDDLE

        ch.set_optical_signal(OpticalSignalBehaviour.FLASH_MIDDLE, RGBColorState.BLUE, 0.75)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711000000000000BSL2", 3)
        assert ch.dimLevel == 0.75
        assert ch.simpleRGBColorState == RGBColorState.BLUE
        assert ch.opticalSignalBehaviour == OpticalSignalBehaviour.FLASH_MIDDLE


def test_notification_light_channel_v2_switch(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711000000000000BSL2", 3)
        assert isinstance(ch, NotificationLightChannel)
        assert ch.on is True

        ch.set_switch_state(False)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711000000000000BSL2", 3)
        assert ch.on is False


def test_optical_signal_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711000000000WRC6230", 9)
        assert isinstance(ch, OpticalSignalChannel)

        ch.set_optical_signal(OpticalSignalBehaviour.FLASH_MIDDLE, RGBColorState.RED, 0.5)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711000000000WRC6230", 9)
        assert ch.dimLevel == 0.5
        assert ch.simpleRGBColorState == RGBColorState.RED
        assert ch.opticalSignalBehaviour == OpticalSignalBehaviour.FLASH_MIDDLE


def test_shading_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F71100BLIND_MODULE00", 1)
        assert isinstance(ch, ShadingChannel)

        assert ch.primaryShadingLevel == 0.94956
        assert ch.secondaryShadingLevel == 0

        ch.set_primary_shading_level(5)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F71100BLIND_MODULE00", 1)
        assert ch.primaryShadingLevel == 5

        ch.set_secondary_shading_level(0.5, 1.0)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F71100BLIND_MODULE00", 1)
        assert ch.primaryShadingLevel == 0.5
        assert ch.secondaryShadingLevel == 1.0


def test_shutter_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711ACBCDABCADCA66", 1)
        assert isinstance(ch, ShutterChannel)
        assert ch.bottomToTopReferenceTime == 30.080000000000002
        assert ch.changeOverDelay == 0.5
        assert ch.delayCompensationValue == 12.7
        assert ch.endpositionAutoDetectionEnabled == True
        assert ch.shutterLevel == 1.0
        assert ch.previousShutterLevel == None
        assert ch.selfCalibrationInProgress == None
        assert ch.topToBottomReferenceTime == 24.68

        ch.set_shutter_level(0.5)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711ACBCDABCADCA66", 1)
        assert ch.shutterLevel == 0.5


def test_switch_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711000000000000FIO6", 11)
        assert isinstance(ch, SwitchChannel)
        assert ch.powerUpSwitchState == "PERMANENT_OFF"
        assert ch.on == False
        assert ch.profileMode == ProfileMode.AUTOMATIC
        assert ch.userDesiredProfileMode == ProfileMode.AUTOMATIC

        ch.set_switch_state(True)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711000000000000FIO6", 11)
        assert ch.on == True

        ch.turn_off()
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711000000000000FIO6", 11)
        assert ch.on == False

        ch.turn_on()
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F711000000000000FIO6", 11)
        assert ch.on == True


def test_switch_measuring_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000108", 1)
        assert isinstance(ch, SwitchMeasuringChannel)
        assert ch.energyCounter == 6.333200000000001
        assert ch.currentPowerConsumption == 0.0
        assert ch.on == False

        ch.reset_energy_counter()
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000108", 1)
        assert ch.energyCounter == 0.0

        ch.turn_on()
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000108", 1)
        assert ch.on == True


def test_switch_measuring_channel_all_attributes(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F71100000000000PSMCO", 1)
        assert isinstance(ch, SwitchMeasuringChannel)
        assert ch.currentDetectionBehavior == "CURRENTDETECTION_ACTIVE"
        assert ch.currentPowerConsumption == -0.1
        assert ch.energyCounter == 0.006500000000000001
        assert ch.energyCounterTwo == 17.299599999999998
        assert ch.energyCounterTwoType == "ENERGY_COUNTER_INPUT_SINGLE_TARIFF"
        assert ch.energyMeterMode == "CONSUMPTION_MEASURING"
        assert ch.powerMeasuringCategory == "OTHER"
        assert ch.powerUpSwitchState == "PERMANENT_ON"


def test_tilt_vibration_sensor_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110TILTVIBRATIONSENSOR", 1)
        assert isinstance(ch, TiltVibrationSensorChannel)

        assert ch.accelerationSensorEventFilterPeriod == 0.5
        assert ch.accelerationSensorMode == AccelerationSensorMode.FLAT_DECT
        assert (
                ch.accelerationSensorNeutralPosition
                == AccelerationSensorNeutralPosition.VERTICAL
        )
        assert (
                ch.accelerationSensorSensitivity
                == AccelerationSensorSensitivity.SENSOR_RANGE_2G
        )
        assert ch.accelerationSensorTriggerAngle == 45
        assert ch.accelerationSensorTriggered == True

        ch.set_acceleration_sensor_event_filter_period(10.0)
        ch.set_acceleration_sensor_mode(AccelerationSensorMode.ANY_MOTION)
        ch.set_acceleration_sensor_sensitivity(
            AccelerationSensorSensitivity.SENSOR_RANGE_4G
        )
        ch.set_acceleration_sensor_trigger_angle(30)

        fake_home.get_current_state()
        ch = fake_home.search_device_by_id("3014F7110TILTVIBRATIONSENSOR")
        assert ch.accelerationSensorEventFilterPeriod == 10.0
        assert ch.accelerationSensorMode == AccelerationSensorMode.ANY_MOTION
        assert (
                ch.accelerationSensorSensitivity
                == AccelerationSensorSensitivity.SENSOR_RANGE_4G
        )
        assert ch.accelerationSensorTriggerAngle == 30


def test_wall_mounted_thermostate_pro_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000022", 1)
        assert ch.actualTemperature == 24.7
        assert ch.display == ClimateControlDisplay.ACTUAL_HUMIDITY
        assert ch.humidity == 43
        assert ch.vaporAmount == 6.177718198711658
        assert ch.setPointTemperature == 5.0
        assert ch.temperatureOffset == 0.0

        ch.set_display(ClimateControlDisplay.ACTUAL)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000022", 1)
        assert ch.display == ClimateControlDisplay.ACTUAL


def test_wall_mounted_thermostate_with_carbon_dioxide_sensor_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F71100000000000SCTHD", 1)
        assert ch.actualTemperature == 22.5
        assert ch.carbonDioxideConcentration == 540.0
        assert ch.channelRole == "WALL_MOUNTED_THERMOSTAT"
        assert ch.display == ClimateControlDisplay.ACTUAL
        assert ch.humidity == 41
        assert ch.setPointTemperature == 22.5
        assert ch.temperatureOffset == 0.0
        assert ch.vaporAmount == 8.169998811318226


def test_water_sensor_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000050", 1)
        assert isinstance(ch, WaterSensorChannel)
        assert ch.acousticAlarmSignal == AcousticAlarmSignal.FREQUENCY_RISING
        assert ch.acousticAlarmTiming == AcousticAlarmTiming.ONCE_PER_MINUTE
        assert ch.acousticWaterAlarmTrigger == WaterAlarmTrigger.WATER_DETECTION
        assert ch.inAppWaterAlarmTrigger == WaterAlarmTrigger.WATER_MOISTURE_DETECTION
        assert ch.moistureDetected is False
        assert ch.sirenWaterAlarmTrigger == WaterAlarmTrigger.WATER_MOISTURE_DETECTION
        assert ch.waterlevelDetected is False

        ch.set_acoustic_alarm_timing(AcousticAlarmTiming.SIX_MINUTES)
        ch.set_acoustic_alarm_signal(AcousticAlarmSignal.FREQUENCY_ALTERNATING_LOW_HIGH)
        ch.set_inapp_water_alarm_trigger(WaterAlarmTrigger.MOISTURE_DETECTION)
        ch.set_acoustic_water_alarm_trigger(WaterAlarmTrigger.NO_ALARM)
        ch.set_siren_water_alarm_trigger(WaterAlarmTrigger.NO_ALARM)

        fake_home.get_current_state()
        fake_home.search_channel("3014F7110000000000000050", 1)
        assert ch.acousticAlarmTiming == AcousticAlarmTiming.SIX_MINUTES
        assert (
                ch.acousticAlarmSignal == AcousticAlarmSignal.FREQUENCY_ALTERNATING_LOW_HIGH
        )
        assert ch.acousticWaterAlarmTrigger == WaterAlarmTrigger.NO_ALARM
        assert ch.inAppWaterAlarmTrigger == WaterAlarmTrigger.MOISTURE_DETECTION
        assert ch.sirenWaterAlarmTrigger == WaterAlarmTrigger.NO_ALARM


async def test_universal_light_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711000000000000RGBW", 1)
        assert isinstance(ch, UniversalLightChannel)
        assert ch.colorTemperature == 4100
        assert ch.channelRole == "UNIVERSAL_LIGHT_ACTUATOR"
        assert ch.dim2WarmActive is False
        assert ch.dimLevel == 0.0
        assert ch.hardwareColorTemperatureColdWhite == 6500
        assert ch.hardwareColorTemperatureWarmWhite == 2000
        assert ch.hue is None
        assert ch.lightSceneId == 0

        await ch.start_light_scene_async(2, 0.8)


async def test_universal_light_channel_color_temperature(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711000000000000RGBW", 1)
        connection_mock = AsyncMock()
        ch._connection = connection_mock

        await ch.set_color_temperature_dim_level_async(2700, 0.5)
        connection_mock.async_post.assert_awaited_with(
            "device/control/setColorTemperatureDimLevel",
            {
                "channelIndex": 1,
                "deviceId": "3014F711000000000000RGBW",
                "colorTemperature": 2700,
                "dimLevel": 0.5,
            },
        )

        await ch.set_color_temperature_dim_level_with_time_async(6500, 1.0, 10, 2)
        connection_mock.async_post.assert_awaited_with(
            "device/control/setColorTemperatureDimLevelWithTime",
            {
                "channelIndex": 1,
                "deviceId": "3014F711000000000000RGBW",
                "colorTemperature": 6500,
                "dimLevel": 1.0,
                "onTime": 10,
                "rampTime": 2,
            },
        )



def test_universal_actuator_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000WUA", 1)
        assert isinstance(ch, UniversalActuatorChannel)
        assert ch.channelRole == "VENTILATION_ACTUATOR"
        assert ch.ventilationLevel == 0.01
        assert ch.ventilationState == "VENTILATION"

        ch.set_ventilation_level(0.5)
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000WUA", 1)
        assert ch.ventilationLevel == 0.5

        ch.set_ventilation_state("NO_VENTILATION")
        fake_home.get_current_state()
        ch = fake_home.search_channel("3014F7110000000000000WUA", 1)
        assert ch.ventilationState == "NO_VENTILATION"


def test_universal_light_group_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711000000000000DALI", 5)
        assert isinstance(ch, UniversalLightChannelGroup)
        assert len(ch.channelSelections) == 3
        assert ch.hardwareColorTemperatureColdWhite == 6500


def test_door_bell_channel_event(fake_home: Home):
    with no_ssl_verification():
        handler = Mock()
        ch = fake_home.search_channel("3014F7110000000000DSDPCB", 1)
        channel_event = ChannelEvent()
        channel_event.from_json(
            {
                "pushEventType": "DEVICE_CHANNEL_EVENT",
                "deviceId": "3014F7110000000000DSDPCB",
                "channelIndex": 1,
                "channelEventType": "DOOR_BELL_SENSOR_EVENT",
                "functionalChannelIndex": 1,
            }
        )
        ch.add_on_channel_event_handler(handler)

        ch.fire_channel_event(channel_event)

        handler.assert_called_once_with(channel_event)


def test_remove_channel_event_handler(fake_home: Home):
    with no_ssl_verification():
        handler = Mock()
        ch = fake_home.search_channel("3014F7110000000000DSDPCB", 1)
        ch.add_on_channel_event_handler(handler)

        ch.remove_on_channel_event_handler(handler)
        ch.remove_on_channel_event_handler(handler)
        ch.fire_channel_event(ChannelEvent())

        handler.assert_not_called()


@pytest.mark.parametrize(
    "channel_event_type",
    [
        "KEY_PRESS_SHORT",
        "KEY_PRESS_LONG",
        "KEY_PRESS_LONG_START",
        "KEY_PRESS_LONG_STOP",
    ],
)
def test_key_press_channel_event(fake_home: Home, channel_event_type: str):
    with no_ssl_verification():
        handler = Mock()
        ch = fake_home.search_channel("3014F711000000000WRC6230", 1)
        channel_event = ChannelEvent()
        channel_event.from_json(
            {
                "pushEventType": "DEVICE_CHANNEL_EVENT",
                "deviceId": "3014F711000000000WRC6230",
                "channelIndex": 1,
                "channelEventType": channel_event_type,
                "functionalChannelIndex": 1,
            }
        )
        ch.add_on_channel_event_handler(handler)

        ch.fire_channel_event(channel_event)

        handler.assert_called_once_with(channel_event)
        assert (
            ChannelEventTypes.from_str(channel_event_type)
            == ChannelEventTypes(channel_event_type)
        )


def test_channel_role_read(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000DSDPCB", 1)
        assert ch.channelRole == "DOOR_BELL_INPUT"

def test_code_protected_primary_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000WKP", 7)

        assert isinstance(ch, CodeProtectedPrimaryActionChannel)
        assert ch.actionCodeConfigured is False
        assert ch.actionParameter == "NOT_CUSTOMISABLE"
        assert ch.authorized is True

def test_code_protected_secondary_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000WKP", 8)

        assert isinstance(ch, CodeProtectedSecondaryActionChannel)

def test_device_blocking_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000000000WKP", 0)
        assert isinstance(ch, DeviceBlockingChannel)


async def test_watering_actuator_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F71100000000000SHWSM", 1)
        assert isinstance(ch, WateringActuatorChannel)

        connection_mock = AsyncMock()
        ch._connection = connection_mock

        await ch.reset_water_volume_async()
        await ch.set_watering_switch_state_async(True)
        await ch.set_watering_switch_state_with_time_async(True, 100)
        await ch.toggle_watering_state_async()

        assert len(connection_mock.mock_calls) == 4


@pytest.mark.asyncio
async def test_water_supply_stop_channel(fake_home_async: Home):
    with no_ssl_verification():
        ch = fake_home_async.search_channel("3014F7110000000000000WSS", 1)
        assert isinstance(ch, WaterSupplyStopChannel)
        assert ch.waterSupplyState == WaterSupplyState.FULL_OPENED

        await ch.set_water_supply_state_async(WaterSupplyState.NO_WATERFLOW)
        await fake_home_async.get_current_state_async()
        ch = fake_home_async.search_channel("3014F7110000000000000WSS", 1)
        assert ch.waterSupplyState == WaterSupplyState.NO_WATERFLOW


@pytest.mark.asyncio
async def test_set_water_supply_state_body():
    connection = AsyncMock()

    await functional_channel_commands.set_water_supply_state_async(
        connection, "device-id", 1, "FULL_OPENED"
    )

    connection.async_post.assert_awaited_once_with(
        "device/control/setWaterSupplyState",
        {"channelIndex": 1, "deviceId": "device-id", "waterSupplyState": "FULL_OPENED"},
    )


def test_soil_moisture_sensor_interface_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F7110000000ELVSHSMSI", 1)
        assert isinstance(ch, SoilMoistureSensorInterfaceChannel)

        assert ch.measuringInterval == 10
        assert ch.soilMoisture == 56
        assert ch.soilMoistureMaximumReference == 3000
        assert ch.soilMoistureMinimumReference == 3900
        assert ch.soilMoistureNeutralMaximum == 80
        assert ch.soilMoistureNeutralMinimum == 20
        assert ch.soilMoistureRawValue == 3439
        assert ch.soilTemperature == 21.5
        assert ch.soilTemperatureNeutralMaximum == 28.0
        assert ch.soilTemperatureNeutralMinimum == 5.0


def test_notification_mp3_sound_channel(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711COMBINATION_SIGNALLING", 1)
        assert isinstance(ch, NotificationMp3SoundChannel)

        assert ch.dimLevel == 0.0
        assert ch.mp3ErrorState == "NO_ERROR"
        assert ch.noSoundLowBat == False
        assert ch.on == False
        assert ch.playingFileActive == False
        assert ch.profileMode == "AUTOMATIC"
        assert ch.simpleRGBColorState == "BLACK"
        assert ch.soundFile == "INTERNAL_SOUNDFILE"
        assert "SECURITY_ALARM" in ch.lightSoundNotificationSettings
        assert ch.lightSoundNotificationSettings["SECURITY_ALARM"]["volumeLevel"] == 0.9


async def test_notification_mp3_sound_channel_control(fake_home: Home):
    with no_ssl_verification():
        ch = fake_home.search_channel("3014F711COMBINATION_SIGNALLING", 1)
        assert isinstance(ch, NotificationMp3SoundChannel)

        connection_mock = AsyncMock()
        ch._connection = connection_mock

        await ch.set_rgb_dim_level_async("RED", 0.5)
        await ch.set_sound_file_volume_level_async("SOUNDFILE_001", 0.8)
        await ch.stop_sound_async()
        await ch.turn_off_async()

        assert len(connection_mock.mock_calls) == 4

@pytest.mark.parametrize(
    ("channel_type", "device_id", "index", "dropped_keys", "expected_class"),
    [
        ("DEVICE_GLASS_DISPLAY", "3014F7110000RAIN_SENSOR", 0, [], DeviceBaseChannel),
        ("UNIVERSAL_DIMMING_CHANNEL", "3014F711A000DIN_RAIL_DIMMER3", 1, [], MultiModeInputDimmerChannel),
        ("WALL_MOUNTED_THERMOSTAT_CHANNEL", "3014F711000BBBB000000000", 1, [], WallMountedThermostatProChannel),
        (
            "WALL_MOUNTED_THERMOSTAT_BASIC_CHANNEL",
            "3014F711000BBBB000000000",
            1,
            ["humidity", "vaporAmount"],
            AnalogRoomControlChannel,
        ),
    ],
)
def test_app_channel_type_uses_existing_class(
    fake_home: Home, caplog, channel_type, device_id, index, dropped_keys, expected_class
):
    # No dump of these channels yet: reuse a fixture channel with the same fields
    device = fake_home.search_device_by_id(device_id)
    js = dict(device._rawJSONData["functionalChannels"][str(index)])
    js["functionalChannelType"] = channel_type
    for key in dropped_keys:
        del js[key]

    with caplog.at_level("WARNING"):
        fc = device._parse_functionalChannel(js, fake_home.groups)

    assert type(fc) is expected_class
    assert fc.functionalChannelType == FunctionalChannelType(channel_type)
    assert caplog.text == ""


@pytest.mark.parametrize(
    ("channel_type", "expected_class", "fields", "expected"),
    [
        (
            "AIR_PRESSURE_SENSOR_CHANNEL",
            AirPressureSensorChannel,
            {"actualTemperature": 21.4, "airPressure": 1013.2},
            {},
        ),
        (
            "NUMBER_VALUE_SENSOR_CHANNEL",
            NumberValueSensorChannel,
            {
                "convertedValue": 12.34,
                "decimalPlaces": 2,
                "factor": 0.01,
                "offset": 0.0,
                "rawValue": 1234,
                "unit": "kWh",
            },
            {},
        ),
        (
            "BASE_WATER_SENSOR_CHANNEL",
            BaseWaterSensorChannel,
            {
                "inAppWaterAlarmTrigger": "WATER_MOISTURE_DETECTION",
                "sirenWaterAlarmTrigger": "NO_ALARM",
                "waterlevelDetected": True,
            },
            {
                "inAppWaterAlarmTrigger": WaterAlarmTrigger.WATER_MOISTURE_DETECTION,
                "sirenWaterAlarmTrigger": WaterAlarmTrigger.NO_ALARM,
            },
        ),
        (
            "TUBULAR_DRIVE_CHANNEL",
            TubularDriveChannel,
            {
                "bottomPositionSet": True,
                "favoritePrimaryShadingPosition": 0.5,
                "obstacleDetectedError": False,
                "processing": False,
                "profileMode": "AUTOMATIC",
                "shutterLevel": 0.3,
                "topPositionSet": True,
            },
            {},
        ),
    ],
)
def test_app_channel_type_own_class(
    fake_home: Home, caplog, channel_type, expected_class, fields, expected
):
    # No dump of these channels yet: fields as the app reads them
    device = fake_home.search_device_by_id("3014F711000BBBB000000000")
    js = {
        "deviceId": device.id,
        "functionalChannelType": channel_type,
        "groupIndex": 1,
        "groups": [],
        "index": 1,
        "label": "",
        **fields,
    }

    with caplog.at_level("WARNING"):
        fc = device._parse_functionalChannel(js, fake_home.groups)

    assert type(fc) is expected_class
    assert caplog.text == ""
    for key, value in fields.items():
        assert getattr(fc, key) == expected.get(key, value)
