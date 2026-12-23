import logging
from enum import StrEnum, auto

logger = logging.getLogger(__name__)


class AutoNameEnum(StrEnum):
    """auto() will generate the name of the attribute as value"""

    def _generate_next_value_(name, start, count, last_values):
        return name

    @classmethod
    def from_str(cls, text: str, default=None):
        """this function will create the enum object based on its string value

        Args:
            text(str): the string value of the enum
            default(AutoNameEnum): a default value if text could not be used
        Returns:
            the enum object or None if the text is None or the default value
        """
        if text is None:
            return None
        try:
            return cls(text)
        except ValueError:
            logger.warning(
                "'%s' isn't a valid option for class '%s'", text, cls.__name__
            )
            return default


class AcousticAlarmTiming(AutoNameEnum):
    PERMANENT = auto()
    THREE_MINUTES = auto()
    SIX_MINUTES = auto()
    ONCE_PER_MINUTE = auto()


class WaterSupplyState(AutoNameEnum):
    UNKNOWN = auto()
    NO_WATERFLOW = auto()
    REDUCED_WATERFLOW = auto()
    FULL_OPENED = auto()


class WaterAlarmTrigger(AutoNameEnum):
    NO_ALARM = auto()
    MOISTURE_DETECTION = auto()
    WATER_DETECTION = auto()
    WATER_MOISTURE_DETECTION = auto()


class AcousticAlarmSignal(AutoNameEnum):
    DISABLE_ACOUSTIC_SIGNAL = auto()
    FREQUENCY_RISING = auto()
    FREQUENCY_FALLING = auto()
    FREQUENCY_RISING_AND_FALLING = auto()
    FREQUENCY_ALTERNATING_LOW_HIGH = auto()
    FREQUENCY_ALTERNATING_LOW_MID_HIGH = auto()
    FREQUENCY_HIGHON_OFF = auto()
    FREQUENCY_HIGHON_LONGOFF = auto()
    FREQUENCY_LOWON_OFF_HIGHON_OFF = auto()
    FREQUENCY_LOWON_LONGOFF_HIGHON_LONGOFF = auto()
    LOW_BATTERY = auto()
    DISARMED = auto()
    INTERNALLY_ARMED = auto()
    EXTERNALLY_ARMED = auto()
    DELAYED_INTERNALLY_ARMED = auto()
    DELAYED_EXTERNALLY_ARMED = auto()
    EVENT = auto()
    ERROR = auto()


class AlarmContactType(AutoNameEnum):
    PASSIVE_GLASS_BREAKAGE_DETECTOR = auto()
    WINDOW_DOOR_CONTACT = auto()


class ClimateControlDisplay(AutoNameEnum):
    ACTUAL = auto()
    SETPOINT = auto()
    ACTUAL_HUMIDITY = auto()


class WindowState(AutoNameEnum):
    OPEN = auto()
    CLOSED = auto()
    TILTED = auto()


class ValveState(AutoNameEnum):
    STATE_NOT_AVAILABLE = auto()
    RUN_TO_START = auto()
    WAIT_FOR_ADAPTION = auto()
    ADAPTION_IN_PROGRESS = auto()
    ADAPTION_DONE = auto()
    TOO_TIGHT = auto()
    ADJUSTMENT_TOO_BIG = auto()
    ADJUSTMENT_TOO_SMALL = auto()
    ERROR_POSITION = auto()


class HeatingValveType(AutoNameEnum):
    NORMALLY_CLOSE = auto()
    NORMALLY_OPEN = auto()


class ContactType(AutoNameEnum):
    NORMALLY_CLOSE = auto()
    NORMALLY_OPEN = auto()


class RGBColorState(AutoNameEnum):
    BLACK = auto()
    BLUE = auto()
    GREEN = auto()
    TURQUOISE = auto()
    RED = auto()
    PURPLE = auto()
    YELLOW = auto()
    WHITE = auto()


class DeviceUpdateStrategy(AutoNameEnum):
    MANUALLY = auto()
    AUTOMATICALLY_IF_POSSIBLE = auto()


class ApExchangeState(AutoNameEnum):
    NONE = auto()
    REQUESTED = auto()
    IN_PROGRESS = auto()
    DONE = auto()
    REJECTED = auto()


class HomeUpdateState(AutoNameEnum):
    UP_TO_DATE = auto()
    UPDATE_AVAILABLE = auto()
    PERFORM_UPDATE_SENT = auto()
    PERFORMING_UPDATE = auto()


class WeatherCondition(AutoNameEnum):
    CLEAR = auto()
    LIGHT_CLOUDY = auto()
    CLOUDY = auto()
    CLOUDY_WITH_RAIN = auto()
    CLOUDY_WITH_SNOW_RAIN = auto()
    HEAVILY_CLOUDY = auto()
    HEAVILY_CLOUDY_WITH_RAIN = auto()
    HEAVILY_CLOUDY_WITH_STRONG_RAIN = auto()
    HEAVILY_CLOUDY_WITH_SNOW = auto()
    HEAVILY_CLOUDY_WITH_SNOW_RAIN = auto()
    HEAVILY_CLOUDY_WITH_THUNDER = auto()
    HEAVILY_CLOUDY_WITH_RAIN_AND_THUNDER = auto()
    FOGGY = auto()
    STRONG_WIND = auto()
    UNKNOWN = auto()


class WeatherDayTime(AutoNameEnum):
    DAY = auto()
    TWILIGHT = auto()
    NIGHT = auto()


class DimmingMode(AutoNameEnum):
    OFF = auto()
    REGULAR_DIMMING = auto()
    LED_DIMMING = auto()


class ClimateControlMode(AutoNameEnum):
    AUTOMATIC = auto()
    MANUAL = auto()
    ECO = auto()


class AbsenceType(AutoNameEnum):
    NOT_ABSENT = auto()
    PERIOD = auto()
    PERMANENT = auto()
    VACATION = auto()
    PARTY = auto()


class EcoDuration(AutoNameEnum):
    ONE = auto()
    TWO = auto()
    FOUR = auto()
    SIX = auto()
    PERMANENT = auto()


class SecurityZoneActivationMode(AutoNameEnum):
    ACTIVATION_WITH_DEVICE_IGNORELIST = auto()
    ACTIVATION_IF_ALL_IN_VALID_STATE = auto()
    ACTIVATION_REQUEST_BASED = auto()


class ClientType(AutoNameEnum):
    APP = auto()
    C2C = auto()
    SMART_WATCH = auto()
    PLUGIN = auto()


class UserRole(AutoNameEnum):
    ADMIN = auto()
    USER = auto()
    RESTRICTED_USER = auto()
    URM_DEACTIVATED_FALLBACK = auto()


class DeviceType(AutoNameEnum):
    DEVICE = auto()
    BASE_DEVICE = auto()
    EXTERNAL = auto()
    PLUGIN_EXTERNAL = auto()
    ACCELERATION_SENSOR = auto()
    ACCESS_POINT = auto()
    ALARM_SIREN_INDOOR = auto()
    ALARM_SIREN_OUTDOOR = auto()
    BLIND_MODULE = auto()
    BRAND_BLIND = auto()
    BRAND_DIMMER = auto()
    BRAND_PUSH_BUTTON = auto()
    BRAND_SHUTTER = auto()
    BRAND_SWITCH_2 = auto()
    BRAND_SWITCH_MEASURING = auto()
    BRAND_SWITCH_NOTIFICATION_LIGHT = auto()
    BRAND_WALL_MOUNTED_THERMOSTAT = auto()
    CARBON_DIOXIDE_SENSOR = auto()
    COMBINATION_SIGNALLING_DEVICE = auto()
    DALI_GATEWAY = auto()
    DIN_RAIL_BLIND_4 = auto()
    DIN_RAIL_SWITCH = auto()
    DIN_RAIL_SWITCH_4 = auto()
    DIN_RAIL_DIMMER_3 = auto()
    DOOR_BELL_BUTTON = auto()
    DOOR_BELL_CONTACT_INTERFACE = auto()
    DOOR_LOCK_DRIVE = auto()
    DOOR_LOCK_DRIVE_PRO = auto()
    DOOR_LOCK_SENSOR = auto()
    ENERGY_SENSORS_INTERFACE = auto()
    FLOOR_TERMINAL_BLOCK_6 = auto()
    FLOOR_TERMINAL_BLOCK_8 = auto()
    FLOOR_TERMINAL_BLOCK_10 = auto()
    FLOOR_TERMINAL_BLOCK_12 = auto()
    FULL_FLUSH_BLIND = auto()
    FULL_FLUSH_CONTACT_INTERFACE = auto()
    FULL_FLUSH_CONTACT_INTERFACE_6 = auto()
    FULL_FLUSH_DIMMER = auto()
    FULL_FLUSH_DOOR_CONTROLLER = auto()
    FULL_FLUSH_WIEGAND_INTERFACE = auto()
    FULL_FLUSH_INPUT_SWITCH = auto()
    FULL_FLUSH_INPUT_SWITCH_COMPACT = auto()
    FULL_FLUSH_LOCK_CONTROLLER = auto()
    FULL_FLUSH_SHUTTER = auto()
    FULL_FLUSH_SWITCH_MEASURING = auto()
    HEATING_SWITCH_2 = auto()
    HEATING_THERMOSTAT = auto()
    HEATING_THERMOSTAT_COMPACT = auto()
    HEATING_THERMOSTAT_COMPACT_PLUS = auto()
    HEATING_THERMOSTAT_EVO = auto()
    HEATING_THERMOSTAT_THREE = auto()
    HEATING_THERMOSTAT_FLEX = auto()
    HOME_CONTROL_ACCESS_POINT = auto()
    HOME_CONTROL_ACCESS_POINT_TWO = auto()
    HOERMANN_DRIVES_MODULE = auto()
    KEY_REMOTE_CONTROL_4 = auto()
    KEY_REMOTE_CONTROL_ALARM = auto()
    KEY_REMOTE_CONTROL_KEY_MATIC = auto()
    LIGHT_SENSOR = auto()
    MOTION_DETECTOR_INDOOR = auto()
    MOTION_DETECTOR_OUTDOOR = auto()
    MOTION_DETECTOR_PUSH_BUTTON = auto()
    MOTION_DETECTOR_SWITCH_OUTDOOR = auto()
    MULTI_IO_BOX = auto()
    OPEN_COLLECTOR_8_MODULE = auto()
    PARTICULATE_MATTER_SENSOR = auto()
    PASSAGE_DETECTOR = auto()
    PLUGGABLE_MAINS_FAILURE_SURVEILLANCE = auto()
    PLUGABLE_SWITCH = auto()
    PLUGABLE_SWITCH_MEASURING = auto()
    PLUGGABLE_DIMMER = auto()
    PRESENCE_DETECTOR_INDOOR = auto()
    PRINTED_CIRCUIT_BOARD_SWITCH_BATTERY = auto()
    PRINTED_CIRCUIT_BOARD_SWITCH_2 = auto()
    PUSH_BUTTON = auto()
    PUSH_BUTTON_6 = auto()
    PUSH_BUTTON_6_LED_SWITCH = auto()
    PUSH_BUTTON_FLAT = auto()
    RAIN_SENSOR = auto()
    REMOTE_CONTROL_8 = auto()
    REMOTE_CONTROL_8_MODULE = auto()
    REMOTE_CONTROL_COMPACT = auto()
    RGBW_DIMMER = auto()
    LIGHT_STRIP_DIMMER = auto()
    ROOM_CONTROL_DEVICE = auto()
    ROOM_CONTROL_DEVICE_ANALOG = auto()
    ROTARY_HANDLE_SENSOR = auto()
    SHUTTER_CONTACT = auto()
    SHUTTER_CONTACT_INTERFACE = auto()
    SHUTTER_CONTACT_INVISIBLE = auto()
    SHUTTER_CONTACT_MAGNETIC = auto()
    SHUTTER_CONTACT_OPTICAL_PLUS = auto()
    SMOKE_DETECTOR = auto()
    SOIL_MOISTURE_SENSOR_INTERFACE = auto()
    STATUS_BOARD_8 = auto()
    SWITCH_MEASURING_CABLE_INDOOR = auto()
    SWITCH_MEASURING_CABLE_OUTDOOR = auto()
    SWITCH_POWER_SUPPLY = auto()
    TEMPERATURE_HUMIDITY_SENSOR = auto()
    TEMPERATURE_HUMIDITY_SENSOR_COMPACT = auto()
    TEMPERATURE_HUMIDITY_SENSOR_DISPLAY = auto()
    TEMPERATURE_HUMIDITY_SENSOR_OUTDOOR = auto()
    TEMPERATURE_SENSOR_2_EXTERNAL_DELTA = auto()
    TEMPERATURE_SENSOR_2_EXTERNAL_DELTA_PLATIN = auto()
    TEMPERATURE_TILT_VIBRATION_SENSOR = auto()
    TILT_VIBRATION_SENSOR = auto()
    TILT_VIBRATION_SENSOR_COMPACT = auto()
    TORMATIC_MODULE = auto()
    ULTRASONIC_DISTANCE_SENSOR = auto()
    USB_SWITCH_MEASURING = auto()
    WALL_MOUNTED_KEY_PAD = auto()
    WALL_MOUNTED_REMOTE_CONTROL_ROTARY_BUTTON = auto()
    WALL_MOUNTED_GLASS_SWITCH = auto()
    WALL_MOUNTED_GLASS_THERMOSTAT = auto()
    WALL_MOUNTED_GLASS_THERMOSTAT_CARBON = auto()
    WALL_MOUNTED_THERMOSTAT_BASIC_HUMIDITY = auto()
    WALL_MOUNTED_THERMOSTAT_PRO = auto()
    WALL_MOUNTED_GARAGE_DOOR_CONTROLLER = auto()
    WALL_MOUNTED_UNIVERSAL_ACTUATOR = auto()
    WATER_SENSOR = auto()
    WATER_SUPPLY_STOP = auto()
    WATERING_ACTUATOR = auto()
    WEATHER_SENSOR = auto()
    WEATHER_SENSOR_PLUS = auto()
    WEATHER_SENSOR_PRO = auto()
    WIRED_BLIND_4 = auto()
    WIRED_DIMMER_3 = auto()
    WIRED_DIN_RAIL_ACCESS_POINT = auto()
    WIRED_FLOOR_TERMINAL_BLOCK_12 = auto()
    WIRED_INPUT_16 = auto()
    WIRED_INPUT_32 = auto()
    WIRED_INPUT_SWITCH_6 = auto()
    WIRED_MOTION_DETECTOR_PUSH_BUTTON = auto()
    WIRED_PRESENCE_DETECTOR_INDOOR = auto()
    WIRED_PUSH_BUTTON_2 = auto()
    WIRED_PUSH_BUTTON_6 = auto()
    WIRED_SWITCH_8 = auto()
    WIRED_SWITCH_4 = auto()
    WIRED_WALL_MOUNTED_THERMOSTAT = auto()
    WIRED_CARBON_TEMPERATURE_HUMIDITY_SENSOR_DISPLAY = auto()
    WIRELESS_ACCESS_POINT_BASIC = auto()
    BASE_MODULE_SENSOR = auto()
    BRAND_DIMMER_INTERNATIONAL = auto()
    BRAND_SWITCH_MEASURING_INTERNATIONAL = auto()
    ENERGY_SENSORS_INTERFACE_INDUCTIVE = auto()
    ENERGY_SENSORS_INTERFACE_LINKY = auto()
    FULL_FLUSH_SWITCH_COMPACT = auto()
    HMIP_CAMERA_EXTERNAL = auto()
    KEY_REMOTE_CONTROL_OUTDOOR = auto()
    LIGHT_BULB = auto()
    MOUNTING_BELT_REMOTE_CONTROL = auto()
    REMOTE_CONTROL_BLIND_4_GROUP = auto()
    RF_LAN_SNIFFER = auto()
    SURFACE_MOUNTED_SWITCH_2 = auto()
    SWITCH_BATTERY = auto()
    TEMPERATURE_AIR_PRESSURE_SENSOR_INDOOR = auto()
    TUBULAR_DRIVE = auto()
    UNIVERSAL_DIMMING_MOTION_DETECTOR = auto()
    UNIVERSAL_DIMMING_PUSH_BUTTON = auto()
    WALL_MOUNTED_GLASS_DISPLAY = auto()
    WALL_MOUNTED_GLASS_DISPLAY_PLUS = auto()
    WALL_MOUNTED_THERMOSTAT = auto()
    WALL_MOUNTED_THERMOSTAT_BASIC = auto()
    WATER_SENSOR_COMPACT = auto()
    WINDOW_DRIVE_MODULE_VEKA = auto()
    WIRED_AIR_VENTILATION_CONTROLLER = auto()
    WIRED_BRAND_PUSH_BUTTON = auto()
    WIRED_FLOOR_TERMINAL_BLOCK_10 = auto()
    WIRED_FLOOR_TERMINAL_BLOCK_6 = auto()
    WIRED_FLOW_REGULATOR = auto()
    WIRED_FLOW_REGULATOR_CARBON_TEMPERATURE_HUMIDITY = auto()
    WIRED_FLOW_REGULATOR_TEMPERATURE_HUMIDITY = auto()
    WIRED_FLOW_SENSOR = auto()
    WIRED_FLOW_SENSOR_VOC_NOX = auto()
    WIRED_LAN_SNIFFER = auto()
    WIRED_MOTION_DETECTOR_SWITCH_OUTDOOR = auto()
    WIRED_PUSH_BUTTON = auto()
    WIRED_TEMPERATURE_HUMIDITY_SENSOR = auto()
    WIRED_TEMPERATURE_HUMIDITY_SENSOR_DISPLAY = auto()
    WIRED_WALL_MOUNTED_GLASS_DISPLAY = auto()
    WIRED_WALL_MOUNTED_GLASS_DISPLAY_PLUS = auto()
    WIRELESS_ACCESS_POINT = auto()


class GroupType(AutoNameEnum):
    GROUP = auto()
    ACCESS_AUTHORIZATION_PROFILE = auto()
    ACCESS_CONTROL = auto()
    ALARM_SWITCHING = auto()
    AUTO_RELOCK_PROFILE = auto()
    DOOR_LOCK_AUTHORIZATION_PROFILE = auto()
    ENERGY = auto()
    ENVIRONMENT = auto()
    EXTENDED_LINKED_GARAGE_DOOR = auto()
    EXTENDED_LINKED_NOTIFICATION = auto()
    EXTENDED_LINKED_SHUTTER = auto()
    EXTENDED_LINKED_SWITCHING = auto()
    EXTENDED_LINKED_VENTILATION = auto()
    HEATING = auto()
    HEATING_CHANGEOVER = auto()
    HEATING_COOLING_DEMAND = auto()
    HEATING_COOLING_DEMAND_BOILER = auto()
    HEATING_COOLING_DEMAND_PUMP = auto()
    HEATING_DEHUMIDIFIER = auto()
    HEATING_EXTERNAL_CLOCK = auto()
    HEATING_FAILURE_ALERT_RULE_GROUP = auto()
    HEATING_HUMIDITY_LIMITER = auto()
    HEATING_TEMPERATURE_LIMITER = auto()
    HOT_WATER = auto()
    HUMIDITY_WARNING_RULE_GROUP = auto()
    INBOX = auto()
    INDOOR_CLIMATE = auto()
    LINKED_SWITCHING = auto()
    LOCK_OUT_PROTECTION_RULE = auto()
    LOCK_PROFILE = auto()
    OPEN_DOOR_NOTIFICATION_RULE_GROUP = auto()
    OVER_HEAT_PROTECTION_RULE = auto()
    SECURITY = auto()
    SECURITY_BACKUP_ALARM_SWITCHING = auto()
    SECURITY_ZONE = auto()
    SHUTTER_PROFILE = auto()
    SHUTTER_WIND_PROTECTION_RULE = auto()
    SMOKE_ALARM_DETECTION_RULE = auto()
    SWITCHING = auto()
    SWITCHING_PROFILE = auto()
    VENTILATION_PROFILE = auto()
    DEMAND_CONTROLLED_VENTILATION_GROUP = auto()
    WATER_ALARM = auto()
    ELECTRICITY_SURPLUS_RULE_GROUP = auto()
    EXTENDED_LINKED_WATERING = auto()
    FALSE_ALARM_PROTECTION_RULE = auto()
    FAN_CONTROL_GROUP = auto()
    GENERIC_DATA = auto()
    HEAT_DEMAND_RULE = auto()
    HEAT_DEMAND_RULE_WITH_LEAD_ROOM = auto()
    HEAT_PUMP_TEMPERATURE_RULE_GROUP = auto()
    LINKED_RAIN_PROTECTION = auto()
    META = auto()
    NO_HEAT_DEMAND_RULE = auto()
    RESIDENT = auto()
    WATERING_PROFILE = auto()


class SecurityEventType(AutoNameEnum):
    SENSOR_EVENT = auto()
    ACCESS_POINT_DISCONNECTED = auto()
    ACCESS_POINT_CONNECTED = auto()
    ACTIVATION_CHANGED = auto()
    SILENCE_CHANGED = auto()
    SABOTAGE = auto()
    MOISTURE_DETECTION_EVENT = auto()
    SMOKE_ALARM = auto()
    EXTERNAL_TRIGGERED = auto()
    OFFLINE_ALARM = auto()
    WATER_DETECTION_EVENT = auto()
    MAINS_FAILURE_EVENT = auto()
    OFFLINE_WATER_DETECTION_EVENT = auto()
    GLASS_BREAKAGE_DETECTION_EVENT = auto()
    HUMAN_EVENT = auto()
    MOTION_BY_CAMERA_EVENT = auto()
    MOTION_EVENT = auto()
    NOISE_EVENT = auto()
    OFFLINE_GLASS_BREAKAGE_DETECTION_EVENT = auto()


class AutomationRuleType(AutoNameEnum):
    SIMPLE = auto()
    GROUP = auto()
    PRADA = auto()


class FunctionalHomeType(AutoNameEnum):
    ACCESS_CONTROL = auto()
    INDOOR_CLIMATE = auto()
    ENERGY = auto()
    LIGHT_AND_SHADOW = auto()
    SECURITY_AND_ALARM = auto()
    WEATHER_AND_ENVIRONMENT = auto()
    GENERIC_DATA = auto()


class EventType(AutoNameEnum):
    SECURITY_JOURNAL_CHANGED = auto()
    GROUP_ADDED = auto()
    GROUP_REMOVED = auto()
    DEVICE_REMOVED = auto()
    DEVICE_CHANGED = auto()
    DEVICE_ADDED = auto()
    DEVICE_CHANNEL_EVENT = auto()
    DEVICE_CODE_STATE_EVENT = auto()
    CLIENT_REMOVED = auto()
    CLIENT_CHANGED = auto()
    CLIENT_ADDED = auto()
    HOME_CHANGED = auto()
    GROUP_CHANGED = auto()
    CONFIG_REPORT_GENERATED = auto()
    CURRENT_STATE = auto()
    HUE_DISCOVER = auto()
    INCLUSION_REQUESTED = auto()
    MY_UPLINK_DISCOVER = auto()
    NONE = auto()


class MotionDetectionSendInterval(AutoNameEnum):
    SECONDS_30 = auto()
    SECONDS_60 = auto()
    SECONDS_120 = auto()
    SECONDS_240 = auto()
    SECONDS_480 = auto()


class SmokeDetectorAlarmType(AutoNameEnum):
    IDLE_OFF = auto()
    PRIMARY_ALARM = auto()
    INTRUSION_ALARM = auto()
    SECONDARY_ALARM = auto()


class LiveUpdateState(AutoNameEnum):
    UP_TO_DATE = auto()
    UPDATE_AVAILABLE = auto()
    UPDATE_INCOMPLETE = auto()
    LIVE_UPDATE_NOT_SUPPORTED = auto()


class OpticalAlarmSignal(AutoNameEnum):
    DISABLE_OPTICAL_SIGNAL = auto()
    BLINKING_ALTERNATELY_REPEATING = auto()
    BLINKING_BOTH_REPEATING = auto()
    DOUBLE_FLASHING_REPEATING = auto()
    FLASHING_BOTH_REPEATING = auto()
    CONFIRMATION_SIGNAL_0 = auto()
    CONFIRMATION_SIGNAL_1 = auto()
    CONFIRMATION_SIGNAL_2 = auto()


class WindValueType(AutoNameEnum):
    CURRENT_VALUE = auto()
    MIN_VALUE = auto()
    MAX_VALUE = auto()
    AVERAGE_VALUE = auto()


class FunctionalChannelType(AutoNameEnum):
    FUNCTIONAL_CHANNEL = auto()
    ACCELERATION_SENSOR_CHANNEL = auto()
    ACCESS_AUTHORIZATION_CHANNEL = auto()
    ACCESS_CONTROLLER_CHANNEL = auto()
    ACCESS_CONTROLLER_WIRED_CHANNEL = auto()
    ALARM_SIREN_CHANNEL = auto()
    ANALOG_OUTPUT_CHANNEL = auto()
    ANALOG_ROOM_CONTROL_CHANNEL = auto()
    BACKLIGHT_CHANNEL = auto()
    BLIND_CHANNEL = auto()
    CHANGE_OVER_CHANNEL = auto()
    CARBON_DIOXIDE_SENSOR_CHANNEL = auto()
    CLIMATE_SENSOR_CHANNEL = auto()
    CODE_PROTECTED_PRIMARY_ACTION_CHANNEL = auto()
    CODE_PROTECTED_SECONDARY_ACTION_CHANNEL = auto()
    CODE_PROTECTED_SINGLE_ACTION_CHANNEL = auto()
    CONTACT_INTERFACE_CHANNEL = auto()
    DEHUMIDIFIER_DEMAND_CHANNEL = auto()
    DEVICE_BASE = auto()
    DEVICE_BASE_FLOOR_HEATING = auto()
    DEVICE_BLOCKING = auto()
    DEVICE_BLOCKING_WITH_TEACHABLE_CODE = auto()
    DEVICE_GLOBAL_PUMP_CONTROL = auto()
    DEVICE_INCORRECT_POSITIONED = auto()
    DEVICE_OPERATIONLOCK = auto()
    DEVICE_OPERATIONLOCK_WITH_SABOTAGE = auto()
    DEVICE_PERMANENT_FULL_RX = auto()
    DEVICE_RECHARGEABLE_WITH_SABOTAGE = auto()
    DEVICE_SABOTAGE = auto()
    DIMMER_CHANNEL = auto()
    DISTANCE_SENSOR_CHANNEL = auto()
    DOOR_CHANNEL = auto()
    DOOR_LOCK_CHANNEL = auto()
    DOOR_LOCK_PRO_CHANNEL = auto()
    DOOR_LOCK_SENSOR_BASE_CHANNEL = auto()
    DOOR_LOCK_SENSOR_CHANNEL = auto()
    DOOR_SWITCH_CHANNEL = auto()
    EXTERNAL_BASE_CHANNEL = auto()
    EXTERNAL_SWITCH_CHANNEL = auto()
    EXTERNAL_UNIVERSAL_LIGHT_CHANNEL = auto()
    ENERGY_SENSORS_INTERFACE_CHANNEL = auto()
    FLOOR_TERMINAL_BLOCK_CHANNEL = auto()
    FLOOR_TERMINAL_BLOCK_LOCAL_PUMP_CHANNEL = auto()
    FLOOR_TERMINAL_BLOCK_MECHANIC_CHANNEL = auto()
    GENERIC_INPUT_CHANNEL = auto()
    HEAT_DEMAND_CHANNEL = auto()
    HEATING_THERMOSTAT_CHANNEL = auto()
    IMPULSE_OUTPUT_CHANNEL = auto()
    INTERNAL_SWITCH_CHANNEL = auto()
    INPUT_QUICK_ACTION_DISPLAY_CHANNEL = auto()
    LIGHT_SENSOR_CHANNEL = auto()
    MAGNETIC_DOOR_SENSOR_CHANNEL = auto()
    MAINS_FAILURE_CHANNEL = auto()
    MOTION_DETECTION_CHANNEL = auto()
    MULTI_MODE_INPUT_BLIND_CHANNEL = auto()
    MULTI_MODE_INPUT_CHANNEL = auto()
    MULTI_MODE_INPUT_DIMMER_CHANNEL = auto()
    MULTI_MODE_LOCK_INPUT_CHANNEL = auto()
    MULTI_MODE_INPUT_SWITCH_CHANNEL = auto()
    NOTIFICATION_LIGHT_CHANNEL = auto()
    NOTIFICATION_MP3_SOUND_CHANNEL = auto()
    OPTICAL_SIGNAL_CHANNEL = auto()
    OPTICAL_SIGNAL_GROUP_CHANNEL = auto()
    PARTICULATE_MATTER_SENSOR_CHANNEL = auto()
    PASSAGE_DETECTOR_CHANNEL = auto()
    PRESENCE_DETECTION_CHANNEL = auto()
    RAIN_DETECTION_CHANNEL = auto()
    ROTARY_HANDLE_CHANNEL = auto()
    ROTARY_WHEEL_CHANNEL = auto()
    SHADING_CHANNEL = auto()
    SHUTTER_CHANNEL = auto()
    SHUTTER_CONTACT_CHANNEL = auto()
    SINGLE_KEY_CHANNEL = auto()
    SMOKE_DETECTOR_CHANNEL = auto()
    SOIL_MOISTURE_SENSOR_INTERFACE_CHANNEL = auto()
    SWITCH_CHANNEL = auto()
    SWITCH_MEASURING_CHANNEL = auto()
    TEMPERATURE_SENSOR_2_EXTERNAL_DELTA_CHANNEL = auto()
    TEMPERATURE_SENSOR_CHANNEL = auto()
    TILT_VIBRATION_SENSOR_CHANNEL = auto()
    UNIVERSAL_ACTUATOR_CHANNEL = auto()
    UNIVERSAL_LIGHT_CHANNEL = auto()
    UNIVERSAL_LIGHT_GROUP_CHANNEL = auto()
    WALL_MOUNTED_THERMOSTAT_PRO_CHANNEL = auto()
    WALL_MOUNTED_THERMOSTAT_WITHOUT_DISPLAY_CHANNEL = auto()
    WALL_MOUNTED_THERMOSTAT_WITH_CARBON_CHANNEL = auto()
    WATER_SENSOR_CHANNEL = auto()
    WATER_SUPPLY_STOP_CHANNEL = auto()
    WATERING_ACTUATOR_CHANNEL = auto()
    WEATHER_SENSOR_CHANNEL = auto()
    WEATHER_SENSOR_PLUS_CHANNEL = auto()
    WEATHER_SENSOR_PRO_CHANNEL = auto()
    AIR_PRESSURE_SENSOR_CHANNEL = auto()
    AIR_VENTILATION_CONTROLLER_CHANNEL = auto()
    AIR_VENTILATION_ROOM_CHANNEL = auto()
    BASE_WATER_SENSOR_CHANNEL = auto()
    BLIND_GROUP_REMOTE_CONTROL_CHANNEL = auto()
    DEVICE_GLASS_DISPLAY = auto()
    ENERGY_SENSORS_INTERFACE_INDUCTIVE_CHANNEL = auto()
    ENERGY_SENSORS_INTERFACE_LINKY_CHANNEL = auto()
    EXTERNAL_ACCESS_EVENT_CHANNEL = auto()
    EXTERNAL_CAMERA_CHANNEL = auto()
    EXTERNAL_DOORBELL_CHANNEL = auto()
    EXTERNAL_DOOR_SWITCH_CHANNEL = auto()
    EXTERNAL_HEAT_PUMP_CHANNEL = auto()
    EXTERNAL_HMIP_CAMERA_CHANNEL = auto()
    EXTERNAL_HOT_WATER_SWITCH_CHANNEL = auto()
    EXTRACTION_FAN_CHANNEL = auto()
    FAN_CONTROL_CHANNEL = auto()
    FLOW_REGULATOR_CHANNEL = auto()
    FLOW_REGULATOR_WITH_CARBON_CHANNEL = auto()
    FLOW_REGULATOR_WITH_CLIMATE_CHANNEL = auto()
    FLOW_SENSOR_CHANNEL = auto()
    FLOW_SENSOR_WITH_VOC_NOX_CHANNEL = auto()
    GENERIC_BATTERY_CHANNEL = auto()
    GENERIC_CLIMATE_SENSOR_CHANNEL = auto()
    GENERIC_COLOR_DIMMER_CHANNEL = auto()
    GENERIC_CONTACT_SENSOR_CHANNEL = auto()
    GENERIC_DIMMER_CHANNEL = auto()
    GENERIC_ELECTRIC_VEHICLE_CHANNEL = auto()
    GENERIC_ENERGY_METER_CHANNEL = auto()
    GENERIC_OCCUPANCY_SENSOR_CHANNEL = auto()
    GENERIC_PARTICULATE_MATTER_SENSOR_CHANNEL = auto()
    GENERIC_SMART_METER_GATEWAY_CHANNEL = auto()
    GENERIC_SMOKE_ALARM_CHANNEL = auto()
    GENERIC_SWITCH_CHANNEL = auto()
    GENERIC_SWITCH_INPUT_CHANNEL = auto()
    GENERIC_THERMOSTAT_CHANNEL = auto()
    GENERIC_WATER_SENSOR_CHANNEL = auto()
    GENERIC_WINDOW_COVERING_CHANNEL = auto()
    INDOOR_CLIMATE_DISPLAY_CHANNEL = auto()
    INPUT_TILE_DISPLAY_CHANNEL = auto()
    NUMBER_VALUE_SENSOR_CHANNEL = auto()
    SUPPLY_FAN_CHANNEL = auto()
    TUBULAR_DRIVE_CHANNEL = auto()
    UNIVERSAL_DIMMING_CHANNEL = auto()
    WALL_MOUNTED_THERMOSTAT_BASIC_CHANNEL = auto()
    WALL_MOUNTED_THERMOSTAT_CHANNEL = auto()
    WEATHER_DISPLAY_CHANNEL = auto()
    WINDOW_DRIVE_CHANNEL = auto()


class ChannelEventTypes(AutoNameEnum):
    DOOR_BELL_SENSOR_EVENT = auto()
    KEY_PRESS_SHORT = auto()
    KEY_PRESS_LONG = auto()
    KEY_PRESS_LONG_START = auto()
    KEY_PRESS_LONG_STOP = auto()
    PASSAGE_LEFT = auto()
    PASSAGE_RIGHT = auto()


class HeatingLoadType(AutoNameEnum):
    LOAD_BALANCING = auto()
    LOAD_COLLECTION = auto()


class DeviceUpdateState(AutoNameEnum):
    UP_TO_DATE = auto()
    TRANSFERING_UPDATE = auto()
    UPDATE_AVAILABLE = auto()
    UPDATE_AUTHORIZED = auto()
    BACKGROUND_UPDATE_NOT_SUPPORTED = auto()


class PassageDirection(AutoNameEnum):
    LEFT = auto()
    RIGHT = auto()


class MultiModeInputMode(AutoNameEnum):
    KEY_BEHAVIOR = auto()
    SWITCH_BEHAVIOR = auto()
    BINARY_BEHAVIOR = auto()


class BinaryBehaviorType(AutoNameEnum):
    NORMALLY_CLOSE = auto()
    NORMALLY_OPEN = auto()


class HeatingFailureValidationType(AutoNameEnum):
    NO_HEATING_FAILURE = auto()
    HEATING_FAILURE_WARNING = auto()
    HEATING_FAILURE_ALARM = auto()


class HumidityValidationType(AutoNameEnum):
    LESSER_LOWER_THRESHOLD = auto()
    GREATER_UPPER_THRESHOLD = auto()
    GREATER_LOWER_LESSER_UPPER_THRESHOLD = auto()


class AccelerationSensorMode(AutoNameEnum):
    ANY_MOTION = auto()
    FLAT_DECT = auto()
    TILT = auto()


class AccelerationSensorNeutralPosition(AutoNameEnum):
    HORIZONTAL = auto()
    VERTICAL = auto()


class AccelerationSensorSensitivity(AutoNameEnum):
    SENSOR_RANGE_16G = auto()
    SENSOR_RANGE_8G = auto()
    SENSOR_RANGE_4G = auto()
    SENSOR_RANGE_2G = auto()
    SENSOR_RANGE_2G_PLUS_SENS = auto()
    SENSOR_RANGE_2G_2PLUS_SENSE = auto()


class NotificationSoundType(AutoNameEnum):
    SOUND_NO_SOUND = auto()
    SOUND_SHORT = auto()
    SOUND_SHORT_SHORT = auto()
    SOUND_LONG = auto()


class DoorState(AutoNameEnum):
    CLOSED = auto()
    OPEN = auto()
    VENTILATION_POSITION = auto()
    POSITION_UNKNOWN = auto()


class DoorCommand(AutoNameEnum):
    OPEN = auto()
    STOP = auto()
    CLOSE = auto()
    PARTIAL_OPEN = auto()


class ShadingStateType(AutoNameEnum):
    NOT_POSSIBLE = auto()
    NOT_EXISTENT = auto()
    POSITION_USED = auto()
    TILT_USED = auto()
    NOT_USED = auto()
    MIXED = auto()


class GroupVisibility(AutoNameEnum):
    INVISIBLE_GROUP_AND_CONTROL = auto()
    INVISIBLE_CONTROL = auto()
    VISIBLE = auto()


class ProfileMode(AutoNameEnum):
    AUTOMATIC = auto()
    MANUAL = auto()


class AlarmSignalType(AutoNameEnum):
    NO_ALARM = auto()
    SILENT_ALARM = auto()
    FULL_ALARM = auto()


class ConnectionType(AutoNameEnum):
    EXTERNAL = auto()
    PLUGIN_EXTERNAL = auto()
    HMIP_RF = auto()
    HMIP_WIRED = auto()
    HMIP_LAN = auto()
    HMIP_WLAN = auto()


class DeviceArchetype(AutoNameEnum):
    EXTERNAL = auto()
    PLUGIN_EXTERNAL = auto()
    HMIP = auto()
    PLUGIN = auto()
    HMIP_EXTERNAL = auto()


class DriveSpeed(AutoNameEnum):
    CREEP_SPEED = auto()
    SLOW_SPEED = auto()
    NOMINAL_SPEED = auto()
    OPTIONAL_SPEED = auto()


class ShadingPackagePosition(AutoNameEnum):
    LEFT = auto()
    RIGHT = auto()
    CENTER = auto()
    SPLIT = auto()
    TOP = auto()
    BOTTOM = auto()
    TDBU = auto()
    NOT_USED = auto()


class LockState(AutoNameEnum):
    OPEN = auto()
    UNLOCKED = auto()
    LOCKED = auto()
    NONE = auto()


class MotorState(AutoNameEnum):
    STOPPED = auto()
    CLOSING = auto()
    OPENING = auto()


class OpticalSignalBehaviour(AutoNameEnum):
    ON = auto()
    BLINKING_MIDDLE = auto()
    FLASH_MIDDLE = auto()
    BILLOW_MIDDLE = auto()
    OFF = auto()


class CliActions(AutoNameEnum):
    SET_DIM_LEVEL = auto()
    SET_LOCK_STATE = auto()
    SET_SHUTTER_LEVEL = auto()
    SET_SHUTTER_STOP = auto()
    SET_SLATS_LEVEL = auto()
    TOGGLE_GARAGE_DOOR = auto()
    SET_SWITCH_STATE = auto()
    RESET_ENERGY_COUNTER = auto()
    SEND_DOOR_COMMAND = auto()
