from datetime import datetime

from bussdcc import ContextProtocol, Event, Message, Process, Severity
from bussdcc.message import DeviceError


def _message_type_segments(msg: Message) -> list[str]:
    cls = type(msg)
    module_parts = cls.__module__.split(".")
    name_parts = cls.__qualname__.split(".")
    return [*module_parts, *name_parts]


class RuntimeStatsProcess(Process):
    name = "runtime_stats"

    def handle_event(self, ctx: ContextProtocol, evt: Event[Message]) -> None:
        payload = evt.payload

        ctx.state.update(
            "runtime_info.stats.message_count",
            lambda v: (v or 0) + 1,
        )

        if payload.severity >= Severity.ERROR:
            ctx.state.update(
                "runtime_info.stats.error_count",
                lambda v: (v or 0) + 1,
            )

        ctx.state.update(
            f"runtime_info.severity.{payload.severity.name.lower()}",
            lambda v: (v or 0) + 1,
        )

        path = "runtime_info.message_types." + ".".join(_message_type_segments(payload))
        ctx.state.update(path, lambda v: (v or 0) + 1)

        if isinstance(payload, DeviceError):
            self._handle_device_error(ctx, evt.time, payload)

    def _handle_device_error(
        self, ctx: ContextProtocol, timestamp: datetime, payload: DeviceError
    ) -> None:
        prefix = f"runtime_info.devices.{payload.device}"

        ctx.state.set(f"{prefix}.kind", payload.kind)

        ctx.state.update(
            f"{prefix}.error_count",
            lambda v: (v or 0) + 1,
        )

        ctx.state.update(
            f"{prefix}.operations.{payload.operation}",
            lambda v: (v or 0) + 1,
        )

        ctx.state.set(f"{prefix}.last_error", payload.error)
        ctx.state.set(f"{prefix}.last_error_at", timestamp)
