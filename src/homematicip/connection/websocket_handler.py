import asyncio
import inspect
import logging
import time
from collections.abc import Callable

import aiohttp
from aiohttp import WSMessage

from homematicip.connection import (
    ATTR_ACCESSPOINT_ID,
    ATTR_AUTH_TOKEN,
    ATTR_CLIENT_AUTH,
    THROTTLE_STATUS_CODE,
    get_ssl_verify,
)
from homematicip.connection.connection_context import ConnectionContext
from homematicip.connection.throttling import record_throttled

LOGGER = logging.getLogger(__name__)


class WebsocketHandler:
    """
    Manages a WebSocket connection to Homematic IP and provides methods for starting, stopping, and processing messages.
    Supports automatic reconnect, adding handlers, and status queries.
    """

    def __init__(self):
        self.INITIAL_BACKOFF = 8
        self.MAX_BACKOFF = 900
        self.HEARTBEAT_INTERVAL = 30
        self.CONNECT_TIMEOUT = 30
        self.MESSAGE_STALE_TIMEOUT = 28800
        # Re-resolve the cloud host after this many consecutive connect
        # failures. The reconnect loop otherwise retries the same cached host
        # forever, which never recovers when that host stays down (HTTP 502).
        self.RELOOKUP_AFTER_ATTEMPTS = 3
        # A connection only counts as working once it stayed open this long.
        # The cloud may accept the handshake and close right away, and
        # resetting the backoff on the handshake alone reconnects in a tight loop.
        self.STABLE_CONNECTION_SECONDS = 10
        # Staleness early-warning thresholds. The MESSAGE_STALE_TIMEOUT
        # safety net only forces a reconnect after 8h; these fire much
        # earlier so consumers can surface the condition to users.
        self.STALE_CHECK_INTERVAL = 60
        self.STALE_WARNING_SECONDS = 300
        self.STALE_ERROR_SECONDS = 1800
        self._stop_event = asyncio.Event()
        self._websocket_connected = asyncio.Event()
        self._reconnect_task = None
        self._ws: aiohttp.ClientWebSocketResponse | None = None
        self._staleness_task: asyncio.Task | None = None
        self._task_lock = asyncio.Lock()
        self._last_message_time: float | None = None
        self._silent_since: float | None = None
        self._message_count = 0
        self._disconnect_notified = True
        self._reconnect_attempt_count = 0
        self._last_disconnect_reason: str | None = None
        self._stale_warning_fired = False
        self._stale_error_fired = False
        self._on_message_handlers: list[Callable] = []
        self._on_connected_handler: list[Callable] = []
        self._on_disconnected_handler: list[Callable] = []
        self._on_reconnect_handler: list[Callable] = []
        self._on_stale_handler: list[Callable] = []

    def add_on_connected_handler(self, handler: Callable):
        """Adds a handler that is called when the connection is established."""
        self._on_connected_handler.append(handler)

    def add_on_disconnected_handler(self, handler: Callable):
        """Adds a handler that is called when the connection is closed."""
        self._on_disconnected_handler.append(handler)

    def add_on_reconnect_handler(self, handler: Callable):
        """Adds a handler that is called when the connection is re-established."""
        self._on_reconnect_handler.append(handler)

    def add_on_message_handler(self, handler: Callable):
        """Adds a handler for incoming messages."""
        self._on_message_handlers.append(handler)

    def add_on_stale_handler(self, handler: Callable):
        """Adds a handler called when the websocket reports connected but has
        gone silent past the configured thresholds.

        Handler signature: ``handler(severity: str, seconds_since: float)``
        where ``severity`` is ``"warning"`` (>= STALE_WARNING_SECONDS) or
        ``"error"`` (>= STALE_ERROR_SECONDS). Each severity fires at most
        once per staleness episode and resets when a fresh message arrives.
        """
        self._on_stale_handler.append(handler)

    async def _staleness_monitor(self):
        """Periodically check for a connected-but-silent websocket and fire
        on_stale handlers when warning/error thresholds are crossed."""
        while not self._stop_event.is_set():
            try:
                await asyncio.sleep(self.STALE_CHECK_INTERVAL)
            except asyncio.CancelledError:
                break
            if not self.is_connected():
                continue
            seconds_since = self._seconds_silent()
            if seconds_since is None:
                continue
            if seconds_since < self.STALE_WARNING_SECONDS:
                self._stale_warning_fired = False
                self._stale_error_fired = False
                continue
            if seconds_since >= self.STALE_ERROR_SECONDS:
                if not self._stale_error_fired:
                    await self._call_handlers(
                        self._on_stale_handler, "error", seconds_since
                    )
                    self._stale_error_fired = True
                continue
            if not self._stale_warning_fired:
                await self._call_handlers(
                    self._on_stale_handler, "warning", seconds_since
                )
                self._stale_warning_fired = True

    def _seconds_silent(self) -> float | None:
        # an outage is not silence, so a new connection starts from zero
        # unless the last one was dropped for being silent
        times = [
            t for t in (self._last_message_time, self._silent_since) if t is not None
        ]
        return time.monotonic() - max(times) if times else None

    async def _call_handlers(self, handlers, *args):
        """Helper function to call handlers (sync and async)."""
        for handler in handlers:
            try:
                if inspect.iscoroutinefunction(handler):
                    await handler(*args)
                else:
                    handler(*args)
            except Exception:
                handler_name = getattr(handler, "__name__", repr(handler))
                LOGGER.exception("Error in handler '%s'", handler_name)

    async def _connect(self, context: ConnectionContext):
        backoff = self.INITIAL_BACKOFF
        went_silent = False
        while not self._stop_event.is_set():
            was_silent, went_silent = went_silent, False
            connected_at = None
            throttled = False
            try:
                if self._reconnect_attempt_count >= self.RELOOKUP_AFTER_ATTEMPTS:
                    await self._relookup_context(context)
                LOGGER.info("Connect to %s", context.websocket_url)

                async with aiohttp.ClientSession() as session:
                    ws = await asyncio.wait_for(
                        session.ws_connect(
                            context.websocket_url,
                            headers={
                                ATTR_AUTH_TOKEN: context.auth_token,
                                ATTR_CLIENT_AUTH: context.client_auth_token,
                                ATTR_ACCESSPOINT_ID: context.accesspoint_id
                            },
                            heartbeat=self.HEARTBEAT_INTERVAL,
                            ssl=get_ssl_verify(
                                context.enforce_ssl, context.ssl_ctx
                            ),
                        ),
                        timeout=self.CONNECT_TIMEOUT,
                    )
                    async with ws:
                        self._ws = ws
                        connected_at = time.monotonic()
                        if not was_silent:
                            self._silent_since = connected_at
                        LOGGER.info(
                            "WebSocket connection established to %s.",
                            context.websocket_url,
                        )
                        self._websocket_connected.set()
                        self._disconnect_notified = False
                        await self._call_handlers(self._on_connected_handler)
                        reason = await self._listen(ws)
                        went_silent = (
                            self._seconds_silent() >= self.MESSAGE_STALE_TIMEOUT
                        )

            except TimeoutError:
                reason = f"Websocket connect timed out after {self.CONNECT_TIMEOUT}s"
            except aiohttp.WSServerHandshakeError as e:
                reason = f"Websocket handshake failed: {e}"
                throttled = e.status == THROTTLE_STATUS_CODE
            except Exception as e:
                reason = f"Websocket lost connection: {e}"
            finally:
                self._ws = None
                await self._cleanup()

            if self._stop_event.is_set():
                break
            if connected_at is not None:
                lifetime = time.monotonic() - connected_at
                reason = f"{reason} after {lifetime:.1f}s"
                if lifetime >= self.STABLE_CONNECTION_SECONDS:
                    backoff = self.INITIAL_BACKOFF
                    self._reconnect_attempt_count = 0
            if throttled:
                # the cloud blocks this IP for a while and every early retry extends the block
                record_throttled()
                backoff = self.MAX_BACKOFF
            await self._handle_reconnect(f"{reason}. Retry in {backoff}s.")
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, self.MAX_BACKOFF)

    async def _relookup_context(self, context: ConnectionContext) -> None:
        try:
            changed = await context.relookup_urls_async()
        except Exception:
            LOGGER.exception("Re-lookup of websocket host failed, keeping current host")
            return
        if changed:
            LOGGER.info("Re-resolved websocket host to %s", context.websocket_url)

    async def reconnect(self) -> None:
        """Close the current connection so the loop connects again.

        The loop connects to the context's websocket url, so this follows a
        host change after :meth:`ConnectionContext.relookup_urls_async`.
        """
        if self._ws is not None:
            await self._ws.close()

    async def _listen(self, ws) -> str:
        """Process messages until the connection ends and return why it ended."""
        while not self._stop_event.is_set():
            try:
                msg = await asyncio.wait_for(
                    ws.receive(),
                    timeout=self.MESSAGE_STALE_TIMEOUT,
                )
            except TimeoutError:
                reason = (
                    "No HomematicIP websocket events received for "
                    f"{self.MESSAGE_STALE_TIMEOUT} seconds despite an open connection. "
                    "Forcing reconnect as a stale-connection safety net."
                )
                LOGGER.warning(reason)
                await ws.close(
                    code=aiohttp.WSCloseCode.GOING_AWAY,
                    message=b"Stale connection safety net",
                )
                return reason

            if msg.type in (aiohttp.WSMsgType.TEXT, aiohttp.WSMsgType.BINARY):
                self._last_message_time = time.monotonic()
                self._message_count += 1
                await self._handle_ws_message(msg)
            elif msg.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED):
                return f"Websocket closed by server with code {ws.close_code}"
            elif msg.type == aiohttp.WSMsgType.ERROR:
                LOGGER.error("Error in websocket: %s", msg)
                return f"Websocket error: {ws.exception()}"
        return "Websocket client stopped"

    async def _handle_ws_message(self, message: WSMessage):
        try:
            await self._call_handlers(self._on_message_handlers, message.data)
        except Exception:
            LOGGER.exception("Error handling message")

    async def _cleanup(self):
        if self._disconnect_notified:
            return
        self._disconnect_notified = True
        self._websocket_connected.clear()
        await self._call_handlers(self._on_disconnected_handler)

    async def _handle_reconnect(self, reason: str):
        self._websocket_connected.clear()
        self._reconnect_attempt_count += 1
        self._last_disconnect_reason = reason
        LOGGER.warning(reason)

        try:
            await self._call_handlers(self._on_reconnect_handler, reason)
        except Exception:
            LOGGER.exception("Error in reconnect handler")

    def _apply_context_settings(self, context: ConnectionContext):
        self.HEARTBEAT_INTERVAL = context.websocket_heartbeat_interval
        self.CONNECT_TIMEOUT = context.websocket_connect_timeout
        self.MESSAGE_STALE_TIMEOUT = context.websocket_message_stale_timeout
        self.INITIAL_BACKOFF = context.websocket_initial_backoff
        self.MAX_BACKOFF = context.websocket_max_backoff

    async def start(self, context: ConnectionContext):
        async with self._task_lock:
            LOGGER.info("Start websocket client...")
            if self.is_running():
                LOGGER.info("WebSocket client is already running.")
                return
            self._apply_context_settings(context)
            self._stop_event.clear()
            self._reconnect_task = asyncio.create_task(self._connect(context))
            self._reconnect_task.add_done_callback(self._handle_task_result)
            self._staleness_task = asyncio.create_task(self._staleness_monitor())
            LOGGER.info("Connect task started.")

    async def stop(self):
        LOGGER.info("Stop websocket client...")
        self._stop_event.set()
        try:
            async with self._task_lock:
                # a handler may call stop() from inside one of these tasks,
                # which then ends through the stop event
                tasks = [
                    task
                    for task in (self._reconnect_task, self._staleness_task)
                    if task and task is not asyncio.current_task()
                ]
                self._reconnect_task = None
                self._staleness_task = None
                for task in tasks:
                    task.cancel()
                if tasks:
                    await asyncio.wait(tasks)
        finally:
            await self._cleanup()
        LOGGER.info("[Stop] WebSocket client stopped.")

    def _handle_task_result(self, task: asyncio.Task):
        try:
            task.result()
        except asyncio.CancelledError:
            LOGGER.info("[Task] Reconnect task was cancelled.")
        except Exception:
            LOGGER.exception("[Task] Error in reconnect task")

    def is_connected(self):
        """Returns True if the WebSocket connection is active."""
        return self._websocket_connected.is_set()

    def is_running(self) -> bool:
        """Returns True if the reconnect loop is currently running."""
        return self._reconnect_task is not None and not self._reconnect_task.done()

    def last_message_time(self) -> float | None:
        """Returns the loop timestamp of the last received WebSocket message."""
        return self._last_message_time

    def message_count(self) -> int:
        """Returns the number of WebSocket messages received in this session."""
        return self._message_count

    def seconds_since_last_message(self) -> float | None:
        """Returns the seconds since the last WebSocket message was received."""
        if self._last_message_time is None:
            return None
        return time.monotonic() - self._last_message_time

    def reconnect_attempt_count(self) -> int:
        """Returns the number of reconnect attempts in the current outage."""
        return self._reconnect_attempt_count

    def last_disconnect_reason(self) -> str | None:
        """Returns the last recorded disconnect or reconnect reason."""
        return self._last_disconnect_reason
