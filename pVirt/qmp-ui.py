import asyncio
import json
from nicegui import ui


class QMPClient:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.reader = None
        self.writer = None
        self.cmd_id = 0
        self.connected = False
        self.lock = asyncio.Lock()

    async def connect(self):
        if self.connected:
            return
        self.reader, self.writer = await asyncio.open_connection(self.host, self.port)
        greeting = await self._read_message()
        print("QMP greeting:", greeting)
        await self._execute_qmp("qmp_capabilities")
        self.connected = True

    async def _read_message(self):
        while True:
            line = await self.reader.readline()
            if not line:
                self.connected = False
                raise ConnectionError("QMP connection closed")
            line = line.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            msg = json.loads(line)
            if "event" in msg:
                print("QMP EVENT:", msg)
                continue
            return msg

    async def _execute_qmp(self, command: str, arguments=None):
        async with self.lock:
            self.cmd_id += 1
            request = {"execute": command, "id": self.cmd_id}
            if arguments is not None:
                request["arguments"] = arguments
            data = json.dumps(request) + "\r\n"
            self.writer.write(data.encode())
            await self.writer.drain()
            while True:
                response = await self._read_message()
                if "event" in response:
                    continue
                if response.get("id") == self.cmd_id:
                    if "error" in response:
                        raise RuntimeError(response["error"])
                    return response.get("return")

    async def hmp(self, command: str):
        return await self._execute_qmp("human-monitor-command", {"command-line": command})

    async def close(self):
        if self.writer:
            self.writer.close()
            try:
                await self.writer.wait_closed()
            except Exception:
                pass
        self.connected = False
        self.reader = None
        self.writer = None


QMP_HOST = "127.0.0.1"
QMP_PORT = 15701
qmp = QMPClient(QMP_HOST, QMP_PORT)


@ui.page("/")
def main_page():
    ui.add_head_html("""
    <style>
    body {
        background: #555555;
    }
    .terminal {
        background: #666666;
        color: #d1d5db;
        font-family: Consolas, "Courier New", monospace;
        font-size: 14px;
        white-space: pre-wrap;
        overflow-y: auto;
    }
    .terminal-input {
        background: #eeeeee !important;
        color: #000000 !important;
        font-family: Consolas, "Courier New", monospace;
    }
    </style>
    """, shared=True)

    output_lines = []
    terminal = ui.column().classes("terminal w-full flex-grow p-4")
    terminal.style("height: calc(100vh - 150px);")

    def append_output(text):
        if text is None:
            return
        output_lines.append(str(text))
        terminal.clear()
        with terminal:
            ui.html(
                "<br>".join(
                    line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    for line in output_lines
                )
            )

    with ui.row().classes("w-full items-center px-4 py-2"):
        ui.label("pVirt QEMU Monitor").classes("text-lg font-bold text-white")
        ui.space()
        status_label = ui.label("● Disconnected").classes("text-red-400")

        async def connect():
            try:
                await qmp.connect()
                status_label.text = "● Connected"
                status_label.classes("text-green-400")
                append_output(f"Connected to QEMU QMP {QMP_HOST}:{QMP_PORT}")
                append_output("")
                append_output("Type 'help' for QEMU commands.")
                append_output("")
                append_output("(qemu) ")
            except Exception as e:
                status_label.text = "● Connection failed"
                status_label.classes("text-red-400")
                append_output(f"ERROR: {e}")

        ui.button("Connect", on_click=connect).props("dense")

    with ui.row().classes("w-full items-center px-4 pb-3"):
        ui.label("(qemu)").classes("text-green-400 font-mono")
        command_input = ui.input().classes("terminal-input flex-grow")
        command_input.props("outlined dense")
        command_input.style("border: 1px solid #374151;")

        async def execute_command():
            command = (command_input.value or "").strip()
            if not command:
                return
            append_output(f"(qemu) {command}")
            command_input.value = ""
            try:
                result = await qmp.hmp(command)
                append_output("" if result is None else str(result))
            except Exception as e:
                append_output(f"ERROR: {e}")
            append_output("")

        ui.button("Send", on_click=execute_command).props("color=primary dense")
        command_input.on("keydown.enter", execute_command)

    with ui.row().classes("w-full px-4 pb-2 gap-1"):
        commands = [
            "info status",
            "info pci",
            "info block",
            "info network",
            "info usb",
            "info chardev",
            "info registers",
        ]
        for command in commands:
            async def run_command(cmd=command):
                command_input.value = cmd
                await execute_command()
            ui.button(command, on_click=run_command).props("dense flat")


ui.run(host="0.0.0.0", port=5580, title="pVirt QEMU Monitor")