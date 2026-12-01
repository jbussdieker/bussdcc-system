import socket
from pathlib import Path
import platform
import plistlib
import subprocess
from typing import Optional

from bussdcc import Service, ContextProtocol

from .. import message


class SystemIdentityService(Service):
    name = "system_identity"
    interval = 1.0

    def start(self, ctx: ContextProtocol) -> None:
        hostname = socket.gethostname()
        model = self._model()
        serial = self._serial()

        ctx.emit(
            message.SystemIdentityEvent(hostname=hostname, model=model, serial=serial)
        )

    def _emit_uptime(self, ctx: ContextProtocol) -> None:
        ctx.emit(
            message.UptimeUpdate(
                uptime=ctx.clock.uptime(),
            )
        )

    def tick(self, ctx: ContextProtocol) -> None:
        self._emit_uptime(ctx)

    def _model(self) -> Optional[str]:
        try:
            match platform.system():
                case "Darwin":
                    return subprocess.check_output(
                        ["sysctl", "-n", "hw.model"], text=True
                    ).strip()

                case "Linux":
                    return Path("/proc/device-tree/model").read_text().strip("\x00\n")

            return None

        except Exception:
            return None

    def _serial(self) -> Optional[str]:
        try:
            match platform.system():
                case "Darwin":
                    output = subprocess.check_output(
                        ["ioreg", "-a", "-rd1", "-c", "IOPlatformExpertDevice"]
                    )
                    return str(plistlib.loads(output)[0].get("IOPlatformSerialNumber"))

                case "Linux":
                    with open("/proc/cpuinfo", "r") as f:
                        for line in f:
                            key, _, value = line.partition(":")
                            if key.strip() == "Serial":
                                return value.strip()

            return None

        except Exception:
            return None
