# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [UNRELEASED](https://github.com/hahn-th/homematicip-rest-api/compare/2.24.0..master)

### Added

- Add support for the HmIP-ESI-I: `DeviceType.ENERGY_SENSORS_INTERFACE_INDUCTIVE` maps to `EnergySensorsInterface`, and the new `EnergySensorInterfaceInductiveChannel` reads the water and gas readings and the leak warning ([#776](https://github.com/hahn-th/homematicip-rest-api/issues/776)).
- Add support for the ELV-SH-CWD: `DeviceType.WATER_SENSOR_COMPACT` maps to `Device`, so its battery and signal strength are read ([#787](https://github.com/hahn-th/homematicip-rest-api/issues/787)).
- `FunctionalChannel.supportedOptionalFeatures` holds the optional features each channel reports, for example which meter an HmIP-ESI-I reads.

### Fixed

- The websocket is no longer reported as stale right after it reconnects from a long outage.
- A device without `lastStatusUpdate`, `rssiDeviceValue` or `rssiPeerValue` loads, the missing values are `None`.
- A channel that fails to parse during a refresh is logged and skipped. Before, it aborted the refresh of all remaining devices.
- A client that fails to parse is logged and skipped. Before, it aborted the refresh.
- Cancelling a task that waits for the websocket to stop now cancels that task. Before, the cancellation was lost.
- The rate limiter keeps working when the system clock is set back.
- A request that waits too long for the rate limiter raises `HmipConnectionError` instead of `TimeoutError`.
- Looking up the cloud hosts again after a connection failure uses the `lookup_url` and `httpx_client_session` the context was built with.
- The warnings about unknown events and unreadable channels no longer contain device IDs.
- An error while handling a known event is no longer logged as an unknown event type.
- Demo home: channel 2 of the HmIPW-DRS4 belongs to its own device, the ELV-SH-BS2 label shows its dash, and the HmIPW-DRAP is keyed by its ID.

## [2.24.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.23.1..2.24.0)

### Added

- Add support for the HmIP-CO, HmIP-CODB-A and HmIP-COL cameras: `DeviceType.HMIP_CAMERA_EXTERNAL` maps to `ExternalDevice`, the new `ExternalHmipCameraChannel` reads the motion, human, noise and doorbell states, and `ExternalBaseChannel` reads `unreach`, `lowBat` and `sabotage` ([#771](https://github.com/hahn-th/homematicip-rest-api/issues/771)).
- Add `AutomationRuleType.GROUP` and `AutomationRuleType.PRADA`, the type of the door control assistant rules. Both load as `Rule` without logging a warning ([#770](https://github.com/hahn-th/homematicip-rest-api/issues/770)).

### Fixed

- `hmip_generate_auth_token` writes `config.ini` readable only by the current user (0600). Before, the file with the auth token got the umask default, usually world-readable.
- `repr()` of `ConnectionContext`, `RestConnection` and `Auth` no longer includes the auth token, client auth token or PIN, so a debug log or diagnostics dump of these objects does not leak them. The same holds for `HmipConfig`.
- Every `Auth` gets its own client ID. Before, all instances in one process shared the ID generated at import, so repeated pairing attempts sent the same `deviceId` ([home-assistant/core#195106](https://github.com/home-assistant/core/issues/195106)).

## [2.23.1](https://github.com/hahn-th/homematicip-rest-api/compare/2.23.0..2.23.1)

### Fixed

- Channel events reach the functional channel named by `functionalChannelIndex`. Before, the lookup used `channelIndex`, which is the key number, so three of the four keys of the `HmIP-WGS` were dropped and the fourth fired on the first key channel ([home-assistant/core#192989](https://github.com/home-assistant/core/issues/192989)).

## [2.23.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.22.0..2.23.0)

### Added

- `UniversalLightChannel` can set the color temperature together with the dim level, with and without on and ramp time.

### Changed

- REST requests use `httpx2` instead of `httpx`, following Home Assistant 2026.11. A client that passes its own `AsyncClient` passes an `httpx2.AsyncClient` now ([#699](https://github.com/hahn-th/homematicip-rest-api/issues/699)).

### Fixed

- The library follows a home that the cloud moved to another host. Before, the state refresh kept retrying the old host, which answers 503, and the websocket stayed connected to it without events.

## [2.22.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.21.0..2.22.0)

### Changed

- After a 429 the library leaves the cloud alone for 15 minutes: the websocket reconnect and `get_current_state_async_with_retry` wait that long, and `homematicip.connection.throttling.throttle_cooldown_remaining()` tells other clients in the same process how long is left. The 429 response is logged with its headers and redacted body.
- Documentation: the API introduction is rewritten for the current classes and the throttling behaviour, CONTRIBUTING.md is new, and the previous maintainer's contact details are gone.

### Fixed

- A failed host lookup raises `HmipConnectionError` instead of the raw httpx error. Home Assistant retries its setup only on that error, so a lookup that failed at boot before the network was up left the integration dead until a manual reload.

## [2.21.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.20.0..2.21.0)

### Added

- `FloorTeminalBlockChannel` and `FloorTerminalBlockLocalPumpChannel` read `valvePosition`, so the valve positions of the HmIP-FAL230 and HmIP-FAL24 actuators are available ([#749](https://github.com/hahn-th/homematicip-rest-api/issues/749)).
- `EnergySensorInterfaceChannel` reads `waterFlow` and `waterVolume`, which newer access point firmware sends (seen with HCU1 1.8.10). Both are `None` when the payload does not carry them.
- The `WATERING_PROFILE` group type is mapped to `WateringProfileGroup`, which reads `profileId`, `profileMode` and `wateringActive` instead of loading as a plain `Group`.

### Changed

- A device or group of a known type that has no class of its own loads as `BaseDevice` or `Group` with a debug message instead of a warning. Unknown types still warn.

## [2.20.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.19.1..2.20.0)

### Added

- `OpticalSignalChannel.set_optical_signal` and `async_set_optical_signal` set an LED of a wired push button on its own channel, as `NotificationLightChannel` already does.

### Changed

- A device, group, rule or functional home that fails to load is logged with its error and skipped, instead of being loaded as an unknown type.

### Fixed

- A device that fails to load no longer leaves every device after it missing or stale.
- A CA file path in `ssl_ctx` works for the websocket and no longer triggers the httpx deprecation warning.

## [2.19.1](https://github.com/hahn-th/homematicip-rest-api/compare/2.19.0..2.19.1)

### Fixed

- The websocket reconnected without any delay when the server closed a connection cleanly right after the handshake. The backoff now resets only once a connection stayed open for `STABLE_CONNECTION_SECONDS` (10 s), and the reconnect reason names the close code and how long the connection lasted ([#729](https://github.com/hahn-th/homematicip-rest-api/issues/729)). Thanks to @Ne0os for the analysis.

## [2.19.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.18.0..2.19.0)

### Added

- Add `FunctionalChannel.remove_on_channel_event_handler`, the counterpart to `add_on_channel_event_handler`.
- Add support for the HmIP-WSS and HmIP-WSS-GB: `DeviceType.WATER_SUPPLY_STOP`, mapped to a `WaterSupplyStop` class, and `FunctionalChannelType.WATER_SUPPLY_STOP_CHANNEL`, mapped to a `WaterSupplyStopChannel` with `set_water_supply_state_async` and the new `WaterSupplyState` enum ([#716](https://github.com/hahn-th/homematicip-rest-api/issues/716)).
- `InternalSwitchChannel` reads `valvePosition` and `climateControlType`.
- `Home.set_cooling_enabled` turns the cooling function of the home on or off (`home/heating/setCoolingEnabled`).
- `DeviceBaseChannel.set_identify` lets a device identify itself (`device/control/setIdentify`), and `identifySupported` tells whether the device has the `IFeatureDeviceIdentify` feature.
- `DimmerChannel` reads `on`, `dimmingMode`, `rampTime`, `dimLevelHighest` and `dimLevelLowest`, with a new `DimmingMode` enum.
- Add `GroupType.WATER_ALARM`, mapped to a `WaterAlarmGroup` with `moistureDetected` and `waterlevelDetected`, the group linking an HmIP-WSS to its water sensors ([#716](https://github.com/hahn-th/homematicip-rest-api/issues/716)).
- `Client.userRole` reads the role of a client (`ADMIN`, `USER`, `RESTRICTED_USER`) with a new `UserRole` enum, and `Home.userRightsManagementActive` tells whether roles are enforced at all.
- Recognize the device, functional channel, group and event type values the Homematic IP app knows. Devices, channels and groups of these types still use the generic classes, push events of the new types reach `onEvent`, and security journal entries without their own class come back as `SecurityEvent`.
- `WALL_MOUNTED_THERMOSTAT_CHANNEL`, `WALL_MOUNTED_THERMOSTAT_BASIC_CHANNEL`, `UNIVERSAL_DIMMING_CHANNEL` and `DEVICE_GLASS_DISPLAY` use `WallMountedThermostatProChannel`, `AnalogRoomControlChannel`, `MultiModeInputDimmerChannel` and `DeviceBaseChannel` instead of the generic `FunctionalChannel`.
- `RestResult.error_code` returns the `errorCode` the cloud sent with a failed request, so callers no longer parse the response body themselves.
- Add `AirPressureSensorChannel`, `NumberValueSensorChannel`, `BaseWaterSensorChannel` and `TubularDriveChannel` for `AIR_PRESSURE_SENSOR_CHANNEL`, `NUMBER_VALUE_SENSOR_CHANNEL`, `BASE_WATER_SENSOR_CHANNEL` and `TUBULAR_DRIVE_CHANNEL`. They read the channel state; the tubular drive has no commands yet.
- `HeatingGroup` reads `boostAllowed`, `dewPointControlEnabled`, `dewPointTemperature`, `humidityLimitPreEnabled`, `humidityLimitPreValue`, `humidityLimiterAlarm`, `switchClimateCoolingEnable`, `switchClimateHeatingEnable`, `valveActualTemperature` and `windowOpenTemperatureCooling`, and `EnergySensorInterfaceChannel` reads `energyMeterRole`.

### Fixed

- `HeatingCoolingProfile.get_details` read the schedule from the request result instead of its JSON and failed with a `TypeError`.
- `set_notification_sound_type` sent the direction as `isHighToLow`, the app sends `highToLow`.

## [2.18.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.17.0..2.18.0)

### Added

- Add support for the ELV-SH-CRC: `DeviceType.REMOTE_CONTROL_COMPACT`, mapped to a `RemoteControlCompact` class ([#707](https://github.com/hahn-th/homematicip-rest-api/issues/707)).
- Add the `EXTENDED_LINKED_VENTILATION` and `VENTILATION_PROFILE` group types, mapped to `ExtendedLinkedVentilationGroup` and `VentilationProfileGroup`.
- Add support for the HmIP-WUA: `DeviceType.WALL_MOUNTED_UNIVERSAL_ACTUATOR`, mapped to a `WallMountedUniversalActuator` class, and `FunctionalChannelType.UNIVERSAL_ACTUATOR_CHANNEL`, mapped to the existing `UniversalActuatorChannel`, which gains `set_ventilation_level` and `set_ventilation_state`.

### Fixed

- `Auth.request_auth_token` and `Auth.confirm_auth_token` raise `HmipConnectionError` when the cloud rejects the request. They read the response field without checking the result before, so a rejected token step failed with a `TypeError`.
- Map the `IFeatureDeviceDaliBusError`, `IOptionalFeatureDeviceInputLayoutMode` and `IOptionalFeatureDimmerState` device features. The first two now expose `daliBusState` and `inputLayoutMode`, and all three stop logging "Optional Device Feature ... is not yet supported".

## [2.17.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.16.0..2.17.0)

### Added

- Add support for the ELV-SH-DUSI: `DeviceType.ULTRASONIC_DISTANCE_SENSOR` with an `UltrasonicDistanceSensor` class, and `FunctionalChannelType.DISTANCE_SENSOR_CHANNEL` with a `DistanceSensorChannel` class ([#701](https://github.com/hahn-th/homematicip-rest-api/issues/701)).
- Add support for the HmIP-WGS: `DeviceType.WALL_MOUNTED_GLASS_SWITCH`, mapped to a `WallMountedGlassSwitch` class ([#182365](https://github.com/home-assistant/core/issues/182365)).
- Add `__str__` to `AsyncHome`, covering access point state, the security and alarm state and the weather. `hmip_cli --listen-events` printed a raw object repr for `HOME_CHANGED` before ([#703](https://github.com/hahn-th/homematicip-rest-api/issues/703)).

## [2.16.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.15.0..2.16.0)

### Added

- Add `set_door_lock_active` / `async_set_door_lock_active` on `DoorSwitchChannel` and `set_door_lock_active_async` in `functional_channel_commands`, covering `setDoorLockActive` and `setDoorLockActiveWithAuthorization`. `True` is "always open" ([#685](https://github.com/hahn-th/homematicip-rest-api/issues/685)).
- Add support for the HmIP-FSI6: `DeviceType.FULL_FLUSH_INPUT_SWITCH_COMPACT`, mapped to `FullFlushInputSwitch` ([#686](https://github.com/hahn-th/homematicip-rest-api/issues/686)).
- Add support for the ELV-SH-TACO: `DeviceType.TEMPERATURE_TILT_VIBRATION_SENSOR` with a `TemperatureTiltVibrationSensor` class, and `FunctionalChannelType.TEMPERATURE_SENSOR_CHANNEL` with a `TemperatureSensorChannel` class ([#690](https://github.com/hahn-th/homematicip-rest-api/issues/690)).
- Add `ignorable_device_channels` to `set_security_zones_activation_with_ignore_list`, and `Home.get_security_zone_activation_problem_channels()`, which returns the blocking channels in the shape that parameter expects. Note that the access point arms regardless of what the list names.

### Removed

- Drop `requests` and `websockets` from the runtime dependencies. Neither is imported by the package.

## [2.15.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.14.1..2.15.0)

### Added

- Add `DeviceType.HOME_CONTROL_ACCESS_POINT_TWO`, mapped to the existing `HomeControlAccessPoint` class. Fixes repeated `'HOME_CONTROL_ACCESS_POINT_TWO' isn't a valid option for class 'DeviceType'` warnings for installations using the Access Point 2 (HmIP-HAP2).
- Add `DeviceType.WALL_MOUNTED_GLASS_THERMOSTAT_CARBON` and a `WallMountedThermostatWithCarbon` class for the HmIP-WGTC. The device type was missing, so the thermostat fell back to `BaseDevice` and exposed none of its readings on the device, even though its `WALL_MOUNTED_THERMOSTAT_WITH_CARBON_CHANNEL` was already supported. `carbonDioxideConcentration`, `actualTemperature`, `humidity`, `setPointTemperature`, `vaporAmount` and `temperatureOffset` are now read from that channel (fixes [#674](https://github.com/hahn-th/homematicip-rest-api/issues/674)).

## [2.14.1](https://github.com/hahn-th/homematicip-rest-api/compare/2.14.0..2.14.1)

### Fixed

- Send `authorizationPin` as an empty string in `pull_latch_async` when no PIN is given. The cloud requires the field to be a string and rejects both `null` and an omitted key with `INVALID_REQUEST`, so the HmIP-FLC door opener could not be triggered at all from a client without a PIN (fixes [#606](https://github.com/hahn-th/homematicip-rest-api/issues/606)).

## [2.14.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.13.4..2.14.0)

### Added

- `set_security_zones_activation_with_ignore_list` arms the request-based alarm panel even though sensors report problems, which is the "arm anyway" the app offers after listing the blocking sensors. It uses the undocumented `home/security/setExtendedZonesActivationWithIgnoreList` endpoint. Since it leaves those entry points unmonitored it is never used automatically, only on an explicit user decision.
- `get_security_zone_activation_problems` resolves an activation result into `{device label: [reason]}`, so a caller can tell the user which sensors blocked arming instead of only that it failed.
- `get_security_zone_low_battery_devices` lists devices with a low battery in the armed zones. A low battery does not block arming, since it is not resolvable at arming time and refusing would leave the home entirely unarmed, but arming with one now logs a warning naming the devices.

### Fixed

- On a request-based alarm panel, arming with an open window failed silently. `home/security/setZonesActivation` answers HTTP 200 with an empty body and does not arm, so the call looked successful while nothing happened and the caller had no way to tell why. `set_security_zones_activation` now uses `home/security/setExtendedZonesActivation` on these panels, which reports the blocking channels, and marks the result unsuccessful when activation was refused. Fixes home-assistant/core#177173.
- `SecurityZoneGroup.ignorableDevices` was always empty. It only collected `ignorableDeviceChannels` entries with `channelIndex == 0`, but the cloud reports sensor channels there (`channelIndex` 1 for shutter contacts). Devices are now resolved from any channel index and listed once.
- Log the response body when the cloud answers with an error status. The HmIP error code (`INVALID_REQUEST`, `CLIENT_ACCESS_DENIED`, ...) is only carried in that body, so a failing call previously logged nothing that identified the cause.
- Keep `None` values visible in the redacted request log, so an unset optional field is distinguishable from a real one.
- Redact the logged error response body with the same key set as the request, and truncate it at 2000 characters. These lines are meant to be pasted into bug reports, and only the request half was redacted.

## [2.13.4](https://github.com/hahn-th/homematicip-rest-api/compare/2.13.3..2.13.4)

### Fixed

- Correct arm/disarm semantics for the request-based alarm panel. Its PRESENCE/ABSENCE zones are mutually exclusive modes rather than the additive INTERNAL/EXTERNAL zones of the classic panel, so `get`/`set_security_zones_activation` now map ABSENCE to armed-away and PRESENCE to armed-home instead of activating both at once (and instead of ignoring an ABSENCE activation). Also default `SecurityZoneGroup.active` to `False` when the cloud omits the `active` key for a disarmed zone.

## [2.13.3](https://github.com/hahn-th/homematicip-rest-api/compare/2.13.2..2.13.3)

### Fixed

- Support the new request-based alarm panel (`securityZoneActivationMode` `ACTIVATION_REQUEST_BASED`). It labels its two security zones `ABSENCE`/`PRESENCE` instead of `INTERNAL`/`EXTERNAL`, which made `get_security_zones_activation` always report disarmed and `set_security_zones_activation` fail with HTTP 400 (unknown group). Both now resolve the zone labels from the home instead of hardcoding them. Added `SecurityZoneActivationMode.ACTIVATION_REQUEST_BASED`.

## [2.13.2](https://github.com/hahn-th/homematicip-rest-api/compare/2.13.1..2.13.2)

### Fixed

- Re-resolve the cloud host after repeated websocket connect failures. The reconnect loop retried the same cached host indefinitely, so when the assigned host went down (returning HTTP 502 on every connect) the connection never recovered even though a fresh lookup would have returned a healthy host. After `WebsocketHandler.RELOOKUP_AFTER_ATTEMPTS` consecutive failures (default 3) the handler now performs a new host lookup before the next attempt. Short outages still recover via cheap same-host retries first; a failing lookup falls back to the current host.

## [2.13.1](https://github.com/hahn-th/homematicip-rest-api/compare/2.13.0..2.13.1)

### Changed

- Lower default `websocket_message_stale_timeout` from 28800 s (8 h) to 1800 s (30 min). The websocket listen loop closes and reconnects when no message arrives within this window while the connection is reported open. The previous 8 h was a conservative last-resort safety net; in practice the websocket can stay healthy at the protocol layer while push events stop arriving, in which case devices appear unavailable until the safety net fires. The new default matches `STALE_ERROR_SECONDS`, the threshold at which the same condition is already reported via the `on_stale` callback. The previous value can be restored by passing `websocket_message_stale_timeout=28800` to `ConnectionContextBuilder.build_context_async` / `build_context`.

## [2.13.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.12.0..2.13.0)

### Added

- Register `DEVICE_CODE_STATE_EVENT` in the `EventType` enum and forward it as a typed event to the originating device. Subscribe via `device.add_on_code_state_event_handler(handler)`; the handler receives a `CodeStateEvent` (`deviceId`, `codeIndex`, `codeState`). The HmIP-WKP keypad emits this event whenever a code is entered. Observed `codeState` values are `KNOWN_CODE_ID_RECEIVED` (valid code; `codeIndex` is the slot of the matched code) and `UNKNOWN_CODE_DETECTED` (wrong code). The raw string is forwarded so consumers can match any future codeState without further library changes. Previously the unknown event type logged a "Unknown EventType" warning on every keypad press (fixes [#668](https://github.com/hahn-th/homematicip-rest-api/issues/668)).
- Add support for HmIP-WRCR (Wall-mount Remote Control - Rotary). New device type `WALL_MOUNTED_REMOTE_CONTROL_ROTARY_BUTTON` with class `WallMountedRemoteControlRotaryButton`, and new functional channel type `ROTARY_WHEEL_CHANNEL` with class `RotaryWheelChannel`. The device exposes a `SINGLE_KEY_CHANNEL` for the centre push button and two `ROTARY_WHEEL_CHANNEL` instances (one per `rotationDirection`: `CLOCK_WISE` / `COUNTER_CLOCK_WISE`).
- Add support for HmIP-KRC-K (Key Ring Remote Control for KeyMatic / door lock). New device type `KEY_REMOTE_CONTROL_KEY_MATIC` with class `KeyRemoteControlKeyMatic`. The four `SINGLE_KEY_CHANNEL` buttons carry `KEY_GROUP_FOR_DOOR_LOCK` as their role.

## [2.12.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.11.0..2.12.0)

### Added

- Add `DOOR_LOCK_AUTHORIZATION_PROFILE` group type with `DoorLockAuthorizationProfileGroup` class. The cloud exposes this group type for HmIP-FLC and similar door-lock devices to control which clients are authorized to operate the lock; previously the group fell back to the base `Group` and emitted a "no class for group" warning at home load.
- Add `pull_latch` / `async_pull_latch` on `AccessAuthorizationChannel` (and the underlying `pull_latch_async` command) to trigger a door opener via the cloud's `device/control/pullLatch` endpoint. This is the correct endpoint for `ACCESS_AUTHORIZATION_CHANNEL` channels with role `DOOR_OPENER_ACTUATOR` (e.g. on HmIP-FLC, HmIP-DLD): the cloud routes the impulse through the access-authorization profile, so calling `startImpulse` directly on the underlying `DOOR_SWITCH_CHANNEL` fails with `CLIENT_ACCESS_DENIED` for non-admin clients. Optional `pin` parameter is forwarded as `authorizationPin` for profiles that require a PIN.
- Extend `ChannelEventTypes` enum with the four channel event type strings the HomematicIP cloud emits for `SINGLE_KEY_CHANNEL` button presses (HmIP-WRC2, HmIP-WRC6, HmIP-WRC6-230, ...):
  - `KEY_PRESS_SHORT`: fires once on a short press
  - `KEY_PRESS_LONG_START`: fires once at the beginning of a long press
  - `KEY_PRESS_LONG`: fires repeatedly (~every 250 ms) while the button is held
  - `KEY_PRESS_LONG_STOP`: fires once when the button is released after a long press
- Add support for HmIP-FDC (Full Flush Door Controller / Türöffner-Aktor): impulse-driven door opener with two MULTI_MODE_LOCK_INPUT_CHANNEL inputs and eight ACCESS_AUTHORIZATION_CHANNEL channels for code/keypad access.

### Changed

- Enable additional ruff rule sets to catch common bugs and tighten code quality:
  - `ASYNC` (async correctness, e.g. `time.sleep` in async functions, `open()` blocking calls)
  - `A` (Python builtin shadowing, e.g. `id`, `type`, `dict` as variable/argument names)
  - `C4`, `ISC`, `TCH`, `TID` (already clean, added for enforcement going forward)
  - `PERF` (manual list-append loops → comprehensions)
  - `PT` (pytest style)
  - `RSE` (unnecessary parens on `raise`)
- Fix all violations exposed by the new rules (~22 changes). Notable: `time.sleep` in async auth flow replaced with `await asyncio.sleep`, internal builtin shadowing renamed (`id` → `gid`/`device_id`, `dict` → `data`, `type` → `enum_type` on the internal `set_attr_from_dict` helper). One public-API parameter name (`anonymizeConfig(format=...)`) is preserved with `# noqa` for backwards compatibility.

## [2.11.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.10.0..2.11.0)

### Added

- Add post-reconnect recovery helpers on `AsyncHome` so long-running clients (e.g. Home Assistant) can move reconnect orchestration out of integration code:
  - `wait_for_websocket_connection_async(timeout, poll_interval, warning_threshold)`: best-effort bounded wait for `websocket_is_connected()` to become `True`, with a configurable warning log if the connection takes longer than expected. Returns `True` on success, `False` on timeout. Rejects non-positive `poll_interval` with `ValueError`.
  - `get_current_state_async_with_retry(initial_delay, max_delay)`: exponential-backoff retry around `get_current_state_async`. Re-raises `HmipAuthenticationError`, `HomeNotInitializedError`, and `asyncio.CancelledError` immediately; retries on `HmipConnectionError` and unforeseen exceptions.
  - `refresh_state_after_reconnect_async(...)`: convenience wrapper that performs the websocket wait followed by the retrying state refresh in one call.

## [2.10.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.9.0..2.10.0)

### Added

- Add websocket staleness detection: configurable warning (5m) and error (30m) thresholds fire registered handlers when the websocket reports connected but has gone silent. Register via `home.set_on_websocket_stale_handler(handler)`. Complements the existing 8h `MESSAGE_STALE_TIMEOUT` reconnect safety net by surfacing the condition much earlier.

### Fixed

- Fix `set_pin_async` leaking the old PIN into the connection's persistent headers (subsequent requests carried it indefinitely)
- Fix SSL verification not actually disabled when `enforce_ssl=False` (REST + websocket)
- Fix race condition in `Buckets.wait_and_take` where concurrent callers could oversubscribe the rate-limit bucket
- Fix duplicate `functionalHome` entries accumulating on repeated state updates for unknown solution types
- Fix README example calling `set_auth_token` before `init()` (would fail with `AttributeError`)
- Fix Python 3.14 compatibility in sync wrappers (`_run_non_async`, `_rest_call`): create an event loop on demand instead of relying on the now-removed default loop behavior
- Fix door-lock `authorizationPin` leaking into debug logs (added to redaction set)
- Fix several `_supportedFeatureAttributeMap` entries that were bare strings instead of lists, so attributes like `colorTemperature` and the particulate-matter / temperature-humidity sensor error flags were never actually set on devices
- Fix `DoorLockDrive.set_lock_state` and `HeatingCoolingProfile.update_profile` sync wrappers dropping the async return value
- Fix docs publish workflow to use `actions-gh-pages` (zensical does not provide `gh-deploy`)

### Changed

- Enable additional ruff rules (`G`, `LOG`, `RUF010`, `RUF012`, `RUF013`); convert log f-strings to lazy formatting and `.error(..., exc_info=True)` to `.exception(...)`; add `ClassVar` annotations to mutable class attributes; explicit `Optional` for parameters defaulting to `None`
- Tighten public API typing: `get_security_zones_activation` now returns `tuple[bool, bool]` (was `(bool, bool)`); add type hints to `init_async`, `init_with_context`, `set_location_async`
- Remove dead public state: `AsyncHome.websocket_reconnect_on_error`, `AsyncHome.onWsError`, `WebsocketHandler.url` (set but never read)

### Deprecated

- `init_async(lookup=False)` / `init(lookup=False)`: the parameter was documented but ignored — the URL lookup always runs. A `DeprecationWarning` now fires when `lookup=False` is passed. Use `init_with_context()` with a pre-built `ConnectionContext` to skip the lookup.

## [2.9.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.8.0..2.9.0)

### Added

- Add support for HmIP-DLP (Door Lock Drive Pro)
- Add Python 3.14 to CI test matrix

### Fixed

- Harden websocket reconnect handling: connect timeout, stale-connection safety net (8h), bounded session lifecycle, explicit CLOSE handling
- Fix docs publish workflow to use zensical instead of mkdocs

### Changed

- Enable additional ruff rules (SIM, RET, PIE, B) for stricter linting
- Replace deprecated `asyncio.iscoroutinefunction` with `inspect.iscoroutinefunction` (Python 3.16 compat)
- Modernize CI workflow actions for Node.js 24 compatibility

## [2.8.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.7.0..2.8.0)

### Added

- Add support for HmIP-SFD (Fine Dust Sensor)
- Add support for HmIP-FWI (Full Flush Wiegand Interface)
- Add ruff linter with CI enforcement (pyflakes, isort, pyupgrade, bugbear)

### Fixed

- Fix ELV-SH-SPS25 missing switch entity in HA (map to PlugableSwitch instead of base Switch)

## [2.7.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.6.0..2.7.0)

### Added

- Add support for HmIP-FLC (Full Flush Lock Controller)
- Add support for HmIP-SMO230 (Motion Detector with Brightness Sensor and Switch - outdoor)
- Add support for HmIP-WRC6-230 (Wall-mount Remote Control - 6x buttons, 230V, with LED)
- Add support for ELV-SH-SPS25 (Switchable Power Supply)
- Add support for ELV-SH-PTI2 (Temperature Difference Sensor 2 - Platin)

### Fixed

- Fix websocket connection state checks for standalone usage
- Harden auth logging to avoid exceptions on missing fields

## [2.6.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.5.0..2.6.0)

### Added

- Add support for HmIP-MP3P (Combination Signalling Device)
- Add extended smoke detector properties for HmIP-SWSD-2
- Add support for HmIP-LSC (Light Strip Controller)
- Add support for HmIP-USBSM (USB Switch Measuring)
- Add support for ELV-SH-SB8 Status Board
- Add support for ELV-SH-PSMCI (Switch Measuring Cable Indoor)
- Add test coverage for HmIPW-DRI16 (Wired Input 16)
- Add HmipAuthenticationError for HTTP 403 responses

### Changed

- Add missing fields to floor terminal block channels (HmIP-FALMOT)

### Fixed

- Fix duplicate getCurrentState API call in hmip_cli

## [2.5.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.4.0..2.5.0) 2026-01-13

### Added

- Add support for HmIP-WGT (thanks to @lackas !)

## [2.4.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.3.1..2.4.0) 2025-11-10

### Added

- Add support for HMIP-FALMOT-C8 (#605)
- Add HMIP-WTH-1 to implemented devices

## [2.3.1](https://github.com/hahn-th/homematicip-rest-api/compare/2.3.0..2.3.1) 2025-10-24

### Fixed

- Fix issue when parsing optional feature flags (#608)

## [2.3.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.2.0..2.3.0) 2025-08-26

### Added 

- Add device SoilMoistureSensorInterface to support ELV-SH-SMSI
- Add channel SoilMoistureSensorInterfaceChannel to support ELV-SH-SMSI
- Add IOptionalFeatureDeviceOperationMode

### Changed

- Bump to aiohttp==3.12.15

### Fixed

- Fix params for sendDoorCommand
- Improve Websocket Handling

## [2.2.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.1.0..2.2.0) 2025-07-18

### Added

- Add IOptionalFeatureOperationDays with attribute operationDays
- Add IOptionalFeatureDeviceFrostProtectionError
- Add IOptionalFeatureDeviceValveError
- Add IOptionalFeatureDeviceWaterError
- Add support for ELV-SH-WSM (Watering Actuator) (#583)

## [2.1.0](https://github.com/hahn-th/homematicip-rest-api/compare/2.0.7..2.1.0) 2025-07-15

### Added

- Add support for HmIPW-DRI16
- Add generic group for OPEN_DOOR_NOTIFICATION_RULE_GROUP

### Changed

- Fix bug in auth CLI

## [2.0.7](https://github.com/hahn-th/homematicip-rest-api/compare/2.0.6..2.0.7) 2025-06-29

### Changed

- Raise HmipConnectionError, if REST-Request in get_state has an error 
- Raise HomeNotInitializedError, if get_state is called before the Home is initialized

## [2.0.6](https://github.com/hahn-th/homematicip-rest-api/compare/2.0.5..2.0.6) 2025-06-19

### Added

- Add module for FunctionalChannel-Commands
- Add hmip_batch commandline tool to execute commands in batch
- Add functions to UNIVERSAL_LIGHT_CHANNEL to control HmIP-RGBW and HmIP-LSC

### Changed

- FunctionalChannels are using the new module for commands
- Improve shutting down of websocket connection

## [2.0.5] 2025-06-12

### Fixed

- Make websocket connection more robust against errors

### Added

- Add support for ELV-SH-WSM (Watering Actuator) (#583)

## [2.0.4] 2025-05-30

### Fixed

- Add attribute "functionalChannelIndex" to ChannelEvent class

## [2.0.3] 2025-05-17

### Added

- Add client type SMART_WATCH
- Add group type AUTO_RELOCK_PROFILE
- Add group type LOCK_PROFILE
- Add device type PLUGIN
- Add device HmIP-WPK
- Add channel CODE_PROTECTED_PRIMARY_ACTION_CHANNEL
- Add channel CODE_PROTECTED_SECONDARY_ACTION_CHANNEL
- Add channel DEVICE_BLOCKING

### Changed

- Replaced websockets lib with aiohttp for websocket connection

## [2.0.2] 2025-05-02

### Added

- Add TILT as option for AccelerationSensorMode

### Removed

- Removed class `SwitchMeasuringCableOutdoor`. The device is represented by `SwitchMeasuring` instead.
- Removed class `PlugableSwitchMeasuring`. The device is represented by `SwitchMeasuring` instead.
- Removed class `BrandSwitchMeasuring`. The device is represented by `SwitchMeasuring` instead.
- Removed class `FullFlushSwitchMeasuring`. The device is represented by `SwitchMeasuring` instead.

## [2.0.1.1] 2025-05-04

### Added

- Add TILT als option for AccelerationSensorMode

### Fixed

- Raise HmipConnectionError, if websocket connection is closed with an error

### Removed

- Removed unused code

## [2.0.1] 2025-04-24

### Added

- Add device HmIP-PMSCO
- Add HmIP-WLAN-HAP-B
- Add HmIP-SMO230
- Add ELV-SH-CTV Tilt Vibration Sensor Compact
- Add ELV-SH-CTH

## [2.0.0] 2025-03-01

:warning: This is a **huge** update with massive api changes!

### Added

- The whole library is Async-first now. All functions are async functions now or calling async functions in the background.
- Completely rewritten RestConnection and WebSocketConnection
- Added RateLimitedRestConnection class to prevent throttling
- Use package `httpx` for rest requests
- Package `aiohttp` is still used for fake server for testing
- Bump `websockets` to websockets>=14.2

### Changed

- Async functions are not at the same classes as sync functions
- Replaced Auth with AsyncAuth. Auth is now async.

### Removed

- Removed all deprecated functions
- Removed all async-dedicated devices and group 

## [1.1.7] 2025-01-28

### Added

- Add support for HmIP-eTRV-3 (thx JoelKle)
- Add support for HmIP-eTRV-F (thx JoelKle)
- Add support for HmIPW-SCTHD

## [1.1.6] 2024-12-15

### Changed

- Removed support for Python lower than 3.12
- [issue: 542] Add support for HmIP-HCU Access Point (#542)
- Make "channelRole" available to FunctionalChannels

## [1.1.5] 2024-12-07

### Added

~~- [issue: 542] Add support for HmIP-HCU Access Point (#542)~~

## [1.1.4] 2024-12-07

### Added

~~- [issue: 542] Add support for HmIP-HCU Access Point (#542)~~

### Changed

- Bump aiohttp from  3.9.4 to 3.10.2
- Bump websockets to websockets 13.1
- Bump requests from 2.31.0 to 2.32.0
- Channel Events are fired by the channel itself.

## [1.1.3] 2024-11-17

### Added

- Add support for channel-events

### Changed

- Use legacy websockets client to avoid issues during connect

## [1.1.2] 2024-07-14

### Added

- Add set_cooling to home to enable/disable cooling

## [1.1.1] 2024-05-08

### Added

- Add support for HmIP-RGBW (readonly)
- Add support for HmIP-DRG-DALI (readonly)
- Add Energy Group
- Add support for Hmip-BSL with Firmware 2.0.2

### Changed

- Bump aiohttp 3.9.0 to aiohttp 3.9.4
- Rename function _restCall to _rest_call
- Rename file HomeMaticIPObject.py to homematicip_object.py

## [1.1.0] 2024-01-06

### Added

- Add support for python 3.12
- Add support for optional feature IFeatureDeviceSensorError
- Add support for optional feature IFeatureDeviceSensorCommunicationError
- Add support for optional feature IOptionalFeatureDeviceErrorLockJammed
- Add support for device HmIP-ESI
- Add support for function channel DeviceOperationLockWithSabotage
- Add new documentation site and workflow

### Changed

- Changed from flat project layout to src based layout. The source code is not placed into ./src folder. The scripts are located in package homematicip.cli
- Replaced versioneer with setuptools-scm to build version infos based on git tags and the building process.

### Fixed

- Fixed an error with --set-lock-state in cli

### Removed

- Dropped support for python < 3.9

## [1.0.16] 2023-10-25

### Added

- CLI: Add argument --set-group-slats-level to set slatsLevel of Groups
- CLI: Add argument --set-slats-level to set slatsLevel of devices.
- CLI: Add argument --print-allowed-commands (-ac) to print allowed commands of device channels
- Add support for ENERGY FunctionalHomes
- Add support for IOptionalFeatureFilteredMulticastRouter

### Fixed

- Set shutterLevel to currentValue if shutterLevel is None in function set_slats_level of FunctionalChannel BlindChannel

## [1.0.15] 2023-08-26

### Added

- :warning: Functions for interacting with the device (set-shutter-level i.E.) are added to functionalChannel classes. This is because actions are bound to channels, not the devices. This is the foundation for more changes in the future. These functions in device classes are deprecated soon.
- Add field channelRole to MultiModeInputChannel
- Default Channel for device HmIP-DLD is set to 1
- HmIP-DLD is a OperationLockableDevice
- Add support for IOptionalFeatureMountingOrientation
- Add support for IOptionalFeatureControlsMountingOrientation
- Add support for HmIP-eTRV-CL

### Fixed

- hmip_cli: Set basic logger level in hmip_cli based on --debug-level argument
- hmip_cli: Use functions from functionalChannels to execute set_shutter_level
- Fix several deprecation warnings

### Changed

- Bump request from 2.28.1 to 2.31.0
- Bump aiohttp from 3.8.1 to 3.8.5
- Drop support for Python 3.8
- Support for Python 3.11 is added

## [1.0.14] 2023-03-04

### Added

- Throw HmipThrottlingError, when REST API returns 429
- Add device HmIPW-DRS4
- Add output for InteralSwitchChannel
- Add HmIPW-FALMOT-12
- Add HmIPW-WTH
- Add HmIPW-FIO6
- Add HmIPW-DRBL4
- Add HmIPW-WRC6
- Add HmIPW-WRC2
- Add OpticalSignalChannel
- Add OpticalSignalGroupChannel
- Add HmIPW-SMI55
- Add HmIPW-SPI
- Add HmIPW-DRAP
- Add HmIP-DSD-PCB
- Add HmIP-DBB
- Add HmIP-SCTH230

## [1.0.13] 2022-12-05

### Fixed

- Fixed device HmIP-DRDI3. Changed parent class from AsyncSwitch to AsyncDimmer

## [1.0.12] 2022-11-30

### Added

- Add Async device for HmIP-DRDI3

## [1.0.11] 2022-11-27

### Added

- Support for Hue devices
  - Unknown devices are now represented by class BaseDevice
  - Add device type ExternalDevice (which represents external devices (Hue))
  - Add deviceArchetype (which differentiates between HMIP and EXTERNAL devices)
  - Add ExternalBaseChannel
  - Add ExternalUniversalLightChannel

## [1.0.10] 2022-11-26

### Added

- CLI: Print result when using set_switch_state and set_dim_level
- Add tests for Multi IO Box HmIP-MIOB

### Fixed

- [issue: 471] Fix AsyncHeatingThermostatEvo

### Changed

- Changed contact email-address for pypi-Package

## [1.0.9] 2022-10-08

### Added

- [issue: 450] Add support for device ELV-SH-BS2
- [issue: 464] Add support for group INDOOR_CLIMATE
- [issue: 465] Add argument --print-infos to CLI to print channels of a device or devices of a group

## [1.0.8] 2022-10-04

### Fixed

- [bug: 463] Add valvePosition for device HmIP-FALMOT-C12
- Fixed --toggle-garage-door in hmip_cli.py

### Added

- [PR: 453] Add support for device HmIP-DLS (Door Lock Sensor)
- [PR: 451] Add support for device HmIP-DLD (Door Lock Drive)
- Add Group AccessAuthorizationProfileGroup
- Add Group AccessControlGroup
- Add argument `--pin 1234` to hmip_cli.py
- Add argument `--set-lock-state OPEN/LOCKED/UNLOCKED` to hmip_cli.py

### Changed

- README.md has been created which replaces README.rst
- Github actions is used for releases and testing

## [1.0.7] 2022-07-25

### Added

- [PR: 449] Add support for Device HmIP-WGC

### Fixed

- Fixed some typos from Version 1.0.5

## [1.0.5] 2022-07-16

### Fixed

- [PR: 447]: Error message when using HmIP-STE2-PCB (There is no class for functionalChannel 'TEMPERATURE_SENSOR_2_EXTERNAL_DELTA_CHANNEL' yet)

### Changed

- [PR: 448]: HomematicIP Rest API should be tested against python versions 3.8, 3.9, 3.10

## [1.0.4] 2022-07-12

### Fixed

- [PR: 444]: the function \_ws_on_message in homematicip/home.py expected two arguments, but just one was provided.

## [1.0.3] 2022-07-06

### General

- [PR: 440]: Do not pass loop for Py3.10 compat

## [1.0.2] 2022-02-03

### Added

### General

- [PR: 413]: added samples

### Changed

- API
  - [PR: 424]: Drop loop kwarg from async_timeout.timeout

## [1.0.1] 2021-05-27

### Added

- Devices
  - [HMIP-DRDI3] (Dimming Actuator Inbound 230V – 3x channels, 200W per channel)
- API
  - Groups
    - [PR: 410] Add support for channel parsing in SECURITY_ZONES and SECURITY_AND_ALARM

## [1.0.0] 2021-04-05

### Added

- Devices
  - [HmIP-STE2-PCB] (Temperature Difference Sensors - 2x sensors)

### Fixed

- API
  - [BUG: 387] Groups were missing in the functional channels of devices
  - [BUG: 398] 'ACCESS_CONTROL' isn't a valid option for class 'FunctionalHomeType'
  - [BUG: 391] There is no class for device 'PUSH_BUTTON_FLAT' yet

## [0.13.1] 2021-01-23

### Added

- API
  - Rules
    - Add async classes and methods for rules
  - Home
    - Added [activate_absence_permanent] method
- Devices
  - [HMIP-DRSI1] (Switch Actuator for DIN rail mount – 1x channel)
  - [HMIP-SRD] (Rain Sensor)
  - [HMIP-WRCC2] (Wall-mount Remote Control – flat)

## [0.13.0] 2020-12-03

### Added

- Devices
  - [HMIP-DRSI4] (Switch Actuator for DIN rail mount – 4x channels)
  - [HMIP-DRBLI4] (Blind Actuator for DIN rail mount – 4 channels)
  - [HMIP-FCI6] (Contact Interface flush-mount – 6x channels)

## [0.12.1] 2020-11-10

### Added

- Devices
  - [HMIP-HDM1] (Hunter Douglas & erfal window blinds)
  - stop method

## [0.12.0] 2020-11-09

### Added

- Devices
  - [HMIP-HDM1] (Hunter Douglas & erfal window blinds)
  - [HMIP-HAP] (HomematicIP Access Point)

### Fixed

- [BUG: 342] NameError: name 'xrange' is not defined on Python 3.8.1

## [0.11.0] 2020-08-31

### Added

- API
  - Home
    - accessPointUpdateStates
- Devices
  - HMIPW-DRD3 (Homematic IP Wired Dimming Actuator – 3x channels)
  - HMIPW-DRS8 (Homematic IP Wired Switch Actuator – 8x channels)
  - HMIPW-DRI32 (Homematic IP Wired Inbound module – 32x channels)
  - HMIP-STV (Inclination and vibration Sensor)
  - Fields
  - connectionType
  - new OptionalFeatures

### Changed

- [BUG: 325] Requirements are now using a min version instead of a pinned version. requirements_dev.txt will still use the pinned versions to make sure that the latest version is compatible with the library.

## [0.10.19] 2020-07-08

### Fixed

- [PR: 320] Fix FSI-16

## [0.10.18] 2020-06-07

### Added

- Devices
  - [HMIP-MOD-HO] (Module for Hörmann drives)
  - [HMIP-FSI16] (Switch Actuator with Push-button Input 230V, 16A)
  - [HMIP-SWDO-PL] (Shutter Contact Plus)
- CLI
  - --channel parameter for turning on/off different channels and not just the first one

## [0.10.17] 2020-02-16

### Fixed

- [PR: 300] Fix AsyncMotionDetectorPushButton

## [0.10.16] 2020-02-16

### Added

- Devices
  - [HMIP-WTH-B] (Wall Thermostat Basic)
  - [ALPHA-IP-RBG] (Alpha IP Wall Thermostat Display)
  - [ALPHA-IP-RBGa] (ALpha IP Wall Thermostat Display analog)

### Fixed

- [BUG: 294]: hmip_cli.py --anonymize will wrongly anonymize other fields

## [0.10.15] 2019-12-30

### Added

- API
  - Groups
    - Created new Async/SwitchBaseGroup class for groups which are using on, dimLevel, lowbat and dutycycle
    - ShutterProfile
- Devices
  - [HMIP-FALMOT-C12] (Floor Heating Actuator – 12x channels, motorised)
  - [HMIP-WHS2] (Switch Actuator for heating systems – 2x channels)
  - [HMIP-PMFS] (Pluggable Power Supply Monitoring)

## [0.10.14] - 2019-12-22

### Added

- API
  - FunctionalChannels:
    - DOOR_CHANNEL
    - DEVICE_RECHARGEABLE_WITH_SABOTAGE
  - ExtendedLinkedShutterGroup.set_slats_level
    - added missing attributes
- Devices

  - HMIP-MOD-TM (Garage Door Module for Novoferm and Tormatic door operators)
  - HMIP-ASIR-O (Alarm Siren - outdoor)

- Groups
  - HOT_WATER
- Python 3.8 support

### Changed

- General
  - removed homematicip-testing package. Pip will automatically install the latest tagged release. For a "nightly" build you just have to run it with the "--pre" argument.

### Fixed

- [BUG: 266]: Anonymize won't work on the Silvercrest models

## [0.10.13] - 2019-10-19

### Changed

- API
  - converted FakeCloudServer to an async implementation
  - the Home websocket can now automatically reopen a lost connection (default)

## [0.10.12] - 2019-09-27

### Added

- API
  - Added event handlers for adding/updating/removing devices and groups
  - fixed cloud bug: DEVICE/GROUP_ADDED will now be generated instead of DEVICE/GROUP_CHANGED on an added device

## [0.10.11] - 2019-09-23

### Added

- Devices
  - HMIP-MOD-RC8 (Open Collector Module Sender - 8x)
  - HMIP-SAM (Acceleration Sensor)

### Deprecated

- API
  - moved homematicip.HomematicIPBaseObject to homematicip.base.HomematicIPBaseObject package

## [0.10.10] - 2019-08-01

### Added

- Devices
  - HMIP-SCI (Contact Interface Sensor)
- API
  - add supported optional features

### Fixes

- [BUG: 223] activateVacation does not work

## [0.10.9] - 2019-07-06

### Added

- API
  - homematicip_demo package for testing against a test server
  - a warning on parsing an enum value from string which isn't currently existing in the API

### Fixes

- [BUG: 220] Support controlMode ECO

## [0.10.8] - 2019-05-23

### Added

- Devices
  - HMIP-PCBS2 (Switch Circuit Board - 2x channels)
  - HMIP-BBL (Blind Actuator for brand switches)
  - HMIP-FAL230-C10 (Floor Heating Actuator – 10x channels, 230V)
  - HMIP-FAL24-C6 (Floor Heating Actuator – 6x channels, 24V)
  - HMIP-FAL24-C10 (Floor Heating Actuator – 10x channels, 24V)
  - Async implementation of HMIP-PCBS-BAT (Printed Circuit Board Switch Battery)

## [0.10.7] - 2019-04-09

### Added

- Devices
  - HMIP-MIOB (Multi IO Box for floor heating & cooling)
- API
  - FunctionalChannels: ANALOG_OUTPUT_CHANNEL, GENERIC_INPUT_CHANNEL
  - WeatherCondition.STRONG_WIND
  - vaporAmount property to WeatherSensorPro, WeatherSensorPlus, WeatherSensor, TemperatureHumiditySensorOutdoor, TemperatureHumiditySensorWithoutDisplay, TemperatureHumiditySensorDisplay, WeatherSensorChannel and Weather

### Fixed

- [BUG: 188] STRONG_WIND Weather condition

## [0.10.6] - 2019-03-02

### Added

- Devices

  - HMIP-FBL (Blind Actuator - flush-mount)
  - HMIP-BRC2 (Remote Control for brand switches – 2 channels)
  - HMIP-eTRV-C (Heating-thermostat compact without display)

- API
  - AutoNameEnum.from*str does now take a default parameter*
  - HeatingThermostat.**valveActualTemperature** = we are now able to read the measured temperature on the VALVE!
  - Async/HeatingFailureAlertRuleGroup

## [0.10.5] - 2019-01-26

### Added

- started with documentation
- Devices
  - HMIP-BSL (Switch Actuator for brand switches – with signal lamp)
  - HMIP-KRC4 (Key Ring Remote Control - 4 buttons)
  - HMIP-SLO (Light Sensor outdoor)
- API
  - Groups
    - Async/AlarmSwitchingGroup
      - added test/set_signal_acoustic methods
    - HeatingGroup
      - added heatingFailureSupported, valveSilentModeEnabled, valveSilentModeSupported properties
    - Async/HeatingFailureAlertRuleGroup

## [0.10.4] - 2019-01-20

### Added

- Devices
  - HMIP-SPDR
  - HMIP-FCI1
- API
  - DeviceUpdateState enum
  - functionalChannel
    - DevicePermanentFullRxChannel
    - PassageDetectorChannel
    - InternalSwitchChannel
    - MultiModeInputChannel
  - Device
    - MotionDetectorPushButton
      - added permanentFullRx property
  - Enums
    - MultiModeInputMode
    - BinaryBehaviorType
  - Group
    - HeatingGroup
      - added set_control_mode method
- CLI
  - added --server-config parameter. Instead of downloading the configuration from the cloud it will load a file.

### Changes

- API
  - moved functionalChannels to homematicip.base

## [0.10.3] - 2019-01-06

### Added

- Devices
  - HMIP-SWO-PL

## [0.10.2] - 2019-01-06

### Added

- Devices
  - HMIP-SMO-A

### Changes

- API
  - Small Bugfix in the aio library

## [0.10.1] - 2018-12-28

### Added

- API
  - FunctionalChannels
    - AlarmSirenChannel
    - FloorTerminalBlockChannel
    - FloorTerminalBlockLocalPumpChannel
    - HeatDemandChannel
    - DehumidifierDemandChannel
  - Enums
    - HeatingLoadType
  - Devices
    - HMIP-FAL230-C6
      - added missing properties

### Changes

- Stability improvements

## [0.10.0] - 2018-12-23

### Added

- Devices

  - HMIP-FDT
  - HMIP-MOD-OC8
  - HMIP-RC8
  - HMIP-SWDM
  - HMIP-SWDM-2
  - HMIP-WRC6

- hmip_cli.py

  - Parameter added: --set-dim-level
  - Parameter added: --reset-energy-counter
  - Parameter added: --set-boost-duration

- API
  - FunctionalChannels
  - [Async]Home
    - get_OAuth_OTK
  - AsyncHome
    - delete_group
    - get_security_journal
    - set_powermeter_unit_price
    - set_timezone
    - set_pin
    - set_zone_activation_delay
  - Home
    - added clearConfig Parameter to get a "fresh" configuration
  - [Async]Switch
    - Added channelIndex Parameter to set_switch_state, turn_on, turn_off
  - [Async]PlugableSwitchMeasuring
    - Added reset_energy_counter
  - [Async]Group
    - added delete method
  - AsyncGroup
    - set_label
  - AsyncHeatingGroup
    - set_boost_duration
  - [Async]SecurityEvents
    - SensorEvent
    - SabotageEvent
    - MoistureDetectionEvent
    - SmokeAlarmEvent
    - ExternalTriggeredEvent
    - OfflineAlarmEvent
    - WaterDetectionEvent
    - MainsFailureEvent
    - OfflineWaterDetectionEvent

### Removed

- hmip_cli.py
  - converting config.py to config.ini

### Deprecated

- homematicip/base/constants.py -> use homematicip/base/enums.py

### Fixed

- [BUG: 141] AsyncSwitchingGroup.turn_off will turn the group on

## [0.9.8] - 2018-07-14

### Added

- API
  - enum backward compatibility for python 3.5
  - FunctionalHomes

## [0.9.7] - 2018-07-06

### Added

- Devices
  - HMIP-SWD
  - HMIP-SMI55

## [0.9.6] - 2018-06-12

### Changed

- API
  -- async packaged got renamed to aio

## [0.9.5] - 2018-06-09

### Added

- API
  -- async auth module

## [0.9.4] - 2018-05-23

### Changed

- API
  -- Support for the new HMIP Cloud Update

[2.0.5]: https://github.com/hahn-th/homematicip-rest-api/compare/2.0.4...2.0.5
[2.0.4]: https://github.com/hahn-th/homematicip-rest-api/compare/2.0.3...2.0.4
[2.0.3]: https://github.com/hahn-th/homematicip-rest-api/compare/2.0.2...2.0.3
[2.0.2]: https://github.com/hahn-th/homematicip-rest-api/compare/2.0.1...2.0.2
[2.0.1]: https://github.com/hahn-th/homematicip-rest-api/compare/2.0.0...2.0.1
[2.0.0]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.7...2.0.0
[1.1.7]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.6...1.1.7
[1.1.6]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.5...1.1.6
[1.1.5]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.4...1.1.5
[1.1.4]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.3...1.1.4
[1.1.3]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.2...1.1.3
[1.1.2]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.1...1.1.2
[1.1.1]: https://github.com/hahn-th/homematicip-rest-api/compare/1.1.0...1.1.1
[1.1.0]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.16...1.1.0
[1.0.16]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.15...1.0.16
[1.0.15]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.14...1.0.15
[1.0.14]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.13...1.0.14
[1.0.13]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.12...1.0.13
[1.0.12]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.11...1.0.12
[1.0.11]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.10...1.0.11
[1.0.10]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.9...1.0.10
[1.0.9]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.8...1.0.9
[1.0.8]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.7...1.0.8
[1.0.7]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.5...1.0.7
[1.0.5]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.4...1.0.5
[1.0.4]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.3...1.0.4
[1.0.3]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.2...1.0.3
[1.0.2]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.1...1.0.2
[1.0.1]: https://github.com/hahn-th/homematicip-rest-api/compare/1.0.0...1.0.1
[1.0.0]: https://github.com/hahn-th/homematicip-rest-api/compare/0.13.1...1.0.0
[0.13.1]: https://github.com/hahn-th/homematicip-rest-api/compare/0.13.0...0.13.1
[0.13.0]: https://github.com/hahn-th/homematicip-rest-api/compare/0.12.1...0.13.0
[0.12.1]: https://github.com/hahn-th/homematicip-rest-api/compare/0.12.0...0.12.1
[0.12.0]: https://github.com/hahn-th/homematicip-rest-api/compare/0.11.0...0.12.0
[0.11.0]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.19...0.11.0
[0.10.19]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.18...0.10.19
[0.10.18]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.17...0.10.18
[0.10.17]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.16...0.10.17
[0.10.16]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.15...0.10.16
[0.10.15]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.14...0.10.15
[0.10.14]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.13...0.10.14
[0.10.13]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.12...0.10.13
[0.10.12]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.11...0.10.12
[0.10.11]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.10...0.10.11
[0.10.10]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.9...0.10.10
[0.10.9]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.8...0.10.9
[0.10.8]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.7...0.10.8
[0.10.7]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.6...0.10.7
[0.10.6]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.5...0.10.6
[0.10.5]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.4...0.10.5
[0.10.4]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.3...0.10.4
[0.10.3]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.2...0.10.3
[0.10.2]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.1...0.10.2
[0.10.1]: https://github.com/hahn-th/homematicip-rest-api/compare/0.10.0...0.10.1
[0.10.0]: https://github.com/hahn-th/homematicip-rest-api/compare/0.9.8...0.10.0
[0.9.8]: https://github.com/hahn-th/homematicip-rest-api/compare/0.9.7...0.9.8
[0.9.7]: https://github.com/hahn-th/homematicip-rest-api/compare/0.9.6...0.9.7
[0.9.6]: https://github.com/hahn-th/homematicip-rest-api/compare/0.9.5...0.9.6
[0.9.5]: https://github.com/hahn-th/homematicip-rest-api/compare/0.9.4...0.9.5
[0.9.4]: https://github.com/hahn-th/homematicip-rest-api/compare/0.9.3.3...0.9.4
[bug: 141]: https://github.com/hahn-th/homematicip-rest-api/issues/141
[bug: 188]: https://github.com/hahn-th/homematicip-rest-api/issues/188
[bug: 220]: https://github.com/hahn-th/homematicip-rest-api/issues/220
[bug: 223]: https://github.com/hahn-th/homematicip-rest-api/issues/223
[bug: 266]: https://github.com/hahn-th/homematicip-rest-api/issues/266
[bug: 294]: https://github.com/hahn-th/homematicip-rest-api/issues/294
[pr: 300]: https://github.com/hahn-th/homematicip-rest-api/pull/300
[pr: 320]: https://github.com/hahn-th/homematicip-rest-api/pull/320
[bug: 325]: https://github.com/hahn-th/homematicip-rest-api/issues/325
[bug: 342]: https://github.com/hahn-th/homematicip-rest-api/issues/342
[bug: 387]: https://github.com/hahn-th/homematicip-rest-api/issues/387
[bug: 391]: https://github.com/hahn-th/homematicip-rest-api/issues/391
[bug: 398]: https://github.com/hahn-th/homematicip-rest-api/issues/398
[pr: 410]: https://github.com/hahn-th/homematicip-rest-api/pull/410
[pr: 410]: https://github.com/hahn-th/homematicip-rest-api/pull/413
[pr: 424]: https://github.com/hahn-th/homematicip-rest-api/pull/424
[pr: 440]: https://github.com/hahn-th/homematicip-rest-api/pull/440
[pr: 440]: https://github.com/hahn-th/homematicip-rest-api/pull/444
[pr: 447]: https://github.com/hahn-th/homematicip-rest-api/pull/447
[pr: 448]: https://github.com/hahn-th/homematicip-rest-api/pull/448
[pr: 449]: https://github.com/hahn-th/homematicip-rest-api/pull/449
[issue: 450]: https://github.com/hahn-th/homematicip-rest-api/issues/450
[pr: 451]: https://github.com/hahn-th/homematicip-rest-api/pull/451
[pr: 453]: https://github.com/hahn-th/homematicip-rest-api/pull/453
[bug: 463]: https://github.com/hahn-th/homematicip-rest-api/issues/463
[issue: 464]: https://github.com/hahn-th/homematicip-rest-api/issues/464
[issue: 465]: https://github.com/hahn-th/homematicip-rest-api/issues/465
[issue: 471]: https://github.com/hahn-th/homematicip-rest-api/issues/471
[issue: 542]: https://github.com/hahn-th/homematicip-rest-api/issues/542
[hmip-falmot-c12]: https://github.com/hahn-th/homematicip-rest-api/issues/281
[hmip-whs2]: https://github.com/hahn-th/homematicip-rest-api/issues/280
[hmip-pmfs]: https://github.com/hahn-th/homematicip-rest-api/issues/282
[hmip-wth-b]: https://github.com/hahn-th/homematicip-rest-api/issues/286
[alpha-ip-rbg]: https://github.com/hahn-th/homematicip-rest-api/issues/290
[alpha-ip-rbga]: https://github.com/hahn-th/homematicip-rest-api/issues/290
[hmip-mod-ho]: https://github.com/hahn-th/homematicip-rest-api/issues/304
[hmip-fsi16]: https://github.com/hahn-th/homematicip-rest-api/issues/310
[hmip-swdo-pl]: https://github.com/hahn-th/homematicip-rest-api/issues/315
[hmip-hdm1]: https://github.com/hahn-th/homematicip-rest-api/issues/332
[hmip-hap]: https://github.com/hahn-th/homematicip-rest-api/issues/335
[hmip-srd]: https://github.com/hahn-th/homematicip-rest-api/issues/375
[hmip-wrcc2]: https://github.com/hahn-th/homematicip-rest-api/issues/373
[hmip-drsi1]: https://github.com/hahn-th/homematicip-rest-api/issues/373
[hmip-ste2-pcb]: https://github.com/hahn-th/homematicip-rest-api/issues/386
[activate_absence_permanent]: https://github.com/hahn-th/homematicip-rest-api/issues/357
[hmip-drdi3]: https://github.com/hahn-th/homematicip-rest-api/pull/405
