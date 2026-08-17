import asyncio
import websockets

from nicegui import app, ui

app.add_static_files("/novnc", "novnc")
# =========================================================
# VM 信息
# =========================================================

VM_LIST = {
    "100": {
        "name": "VM-100",
        "vnc_port": 15700,
        "vnc_password": "123456",
    },

    "101": {
        "name": "VM-101",
        "vnc_port": 15701,
        "vnc_password": "abcdef",
    },
}


# =========================================================
# VNC WebSocket Proxy
# =========================================================

@app.websocket('/novnc')
async def vnc_proxy(websocket):

    print(f'Browser VNC connection: ...')

    # -----------------------------------------------------
    # 2. QEMU WebSocket
    # -----------------------------------------------------

    qemu_ws_url = f'ws://127.0.0.1:15701/'

    print(

        f'-> QEMU {qemu_ws_url}'
    )

    try:

        async with websockets.connect(
            qemu_ws_url,
            max_size=None,
        ) as qemu_ws:

            # =============================================
            # Browser -> QEMU
            # =============================================

            async def browser_to_qemu():

                try:

                    while True:

                        message = await websocket.receive()

                        message_type = message.get('type')

                        if message_type == 'websocket.disconnect':
                            break

                        if message.get('text') is not None:

                            await qemu_ws.send(
                                message['text']
                            )

                        elif message.get('bytes') is not None:

                            await qemu_ws.send(
                                message['bytes']
                            )

                except Exception as e:

                    print(
                        f'Browser -> QEMU closed: '
                        f'{e}'
                    )

            # =============================================
            # QEMU -> Browser
            # =============================================

            async def qemu_to_browser():

                try:

                    async for message in qemu_ws:

                        if isinstance(message, bytes):

                            await websocket.send_bytes(
                                message
                            )

                        else:

                            await websocket.send_text(
                                message
                            )

                except Exception as e:

                    print(
                        f'QEMU -> Browser closed: '
                        f'{e}'
                    )

            # =============================================
            # 双向转发
            # =============================================

            await asyncio.gather(
                browser_to_qemu(),
                qemu_to_browser(),
            )

    except Exception as e:

        print(
            f'Cannot connect QEMU VNC: '

        )

    finally:

        try:
            await websocket.close()
        except Exception:
            pass


# =========================================================
# 测试页面
# =========================================================

@ui.page('/')
def index():

    ui.label('pVirt VNC Proxy Test')

    ui.link(
        'Open VM 100 console',
        '/novnc/vnc.html?path=&autoconnect=1'
    )


# =========================================================
# 启动
# =========================================================

ui.run(
    host='0.0.0.0',
    port=5180, uvicorn_logging_level='debug'
)