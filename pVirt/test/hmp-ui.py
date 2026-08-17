import asyncio

from nicegui import ui, app, context

from auth.session import get_session
from qemu.monitor import Monitor


# =========================================================
# HMP Monitor Terminal
# =========================================================

def monitor_page(vm_name: str = '', monitor_port: int = 15701):

    # -----------------------------------------------------
    # Session
    # -----------------------------------------------------
    try:
        sid = context.client.request.session['id']
    except Exception:
        sid = None

    if not sid or not get_session(sid):
        ui.navigate.to('/')
        return

    # -----------------------------------------------------
    # Monitor
    # -----------------------------------------------------
    monitor = Monitor(
        host='127.0.0.1',
        port=monitor_port,
    )

    # -----------------------------------------------------
    # 页面
    # -----------------------------------------------------
    with ui.column().classes(
        'w-full h-screen bg-gray-950 text-gray-200'
    ):

        # =================================================
        # Header
        # =================================================
        with ui.row().classes(
            'w-full h-12 items-center px-4 '
            'bg-gray-900 border-b border-gray-700'
        ):

            ui.label(
                f'HMP Console - {vm_name}'
            ).classes(
                'text-sm font-bold'
            )

            ui.space()

            status = ui.label(
                'Disconnected'
            ).classes(
                'text-xs text-red-400'
            )

            ui.button(
                'Reconnect',
                icon='refresh'
            ).props(
                'flat dense'
            ).on(
                'click',
                lambda: connect_monitor()
            )

            ui.button(
                'Close',
                icon='close'
            ).props(
                'flat dense'
            ).on(
                'click',
                lambda: close_monitor()
            )

        # =================================================
        # Terminal output
        # =================================================
        terminal = ui.log().classes(
            'w-full flex-1 '
            'bg-black text-green-400 '
            'font-mono text-sm '
            'p-3'
        )

        # =================================================
        # Input
        # =================================================
        with ui.row().classes(
            'w-full min-h-12 '
            'items-center '
            'px-3 '
            'bg-gray-900 '
            'border-t border-gray-700'
        ):

            ui.label(
                '(qemu) '
            ).classes(
                'font-mono text-green-400'
            )

            command = ui.input(
                placeholder='Enter HMP command...'
            ).props(
                'borderless'
            ).classes(
                'flex-1 font-mono text-green-300'
            )

            ui.button(
                'Send',
                icon='send'
            ).props(
                'dense'
            ).on(
                'click',
                lambda: execute_command()
            )

    # =====================================================
    # Functions
    # =====================================================

    async def connect_monitor():

        status.text = 'Connecting...'
        status.classes(
            remove='text-red-400 text-green-400',
            add='text-yellow-400'
        )

        def do_connect():
            return monitor.connect()

        ok = await asyncio.to_thread(do_connect)

        if ok:

            status.text = 'Connected'

            status.classes(
                remove='text-red-400 text-yellow-400',
                add='text-green-400'
            )

            terminal.push(
                f'Connected to QEMU HMP '
                f'{monitor.host}:{monitor.port}'
            )

            if monitor.header:
                terminal.push(
                    monitor.header.rstrip()
                )

        else:

            status.text = 'Disconnected'

            status.classes(
                remove='text-green-400 text-yellow-400',
                add='text-red-400'
            )

            terminal.push(
                'ERROR: Unable to connect to QEMU monitor.'
            )

    async def execute_command():

        cmd = command.value

        if not cmd:
            return

        command.value = ''

        # ---------------------------------------------
        # 显示用户输入
        # ---------------------------------------------
        terminal.push(
            f'(qemu) {cmd}'
        )

        # ---------------------------------------------
        # 未连接
        # ---------------------------------------------
        if not monitor.connected:

            terminal.push(
                'ERROR: Monitor is not connected.'
            )

            return

        # ---------------------------------------------
        # 执行 HMP
        # ---------------------------------------------
        def do_execute():
            return monitor.execute(cmd)

        try:

            response = await asyncio.to_thread(
                do_execute
            )

            if response:

                terminal.push(
                    response.rstrip()
                )

            else:

                terminal.push(
                    '(no response)'
                )

        except Exception as e:

            terminal.push(
                f'ERROR: {e}'
            )

            monitor.connected = False

            status.text = 'Disconnected'

            status.classes(
                remove='text-green-400 text-yellow-400',
                add='text-red-400'
            )

    async def close_monitor():

        await asyncio.to_thread(
            monitor.close
        )

        status.text = 'Disconnected'

        status.classes(
            remove='text-green-400 text-yellow-400',
            add='text-red-400'
        )

        terminal.push(
            'Monitor connection closed.'
        )

    # -----------------------------------------------------
    # Enter
    # -----------------------------------------------------

    command.on(
        'keydown.enter',
        execute_command
    )

    # -----------------------------------------------------
    # 页面打开自动连接
    # -----------------------------------------------------

    ui.timer(
        0.1,
        connect_monitor,
        once=True,
    )

    # -----------------------------------------------------
    # Client disconnect
    # -----------------------------------------------------

    def cleanup():

        try:
            monitor.close()
        except Exception:
            pass

    context.client.on_disconnect(cleanup)