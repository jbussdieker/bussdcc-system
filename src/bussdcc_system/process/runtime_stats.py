from bussdcc import ContextProtocol, Event, Message, Process, Severity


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
