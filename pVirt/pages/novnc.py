import asyncio
import websockets
from fastapi import WebSocket, WebSocketDisconnect
from nicegui import app
from auth.session import get_session


@app.websocket('/qemu/vnc/{vnc_wsport}')
async def vnc_proxy(websocket: WebSocket, vnc_wsport: str):
    # await websocket.accept(subprotocol='binary')
    # print(websocket.session)
    session_id = websocket.session['id']
    # print('session_id:', session_id)
    session_lo = get_session(session_id=session_id)
    if not session_lo:
        print('VNC: session cookie missing')
        await websocket.close(code=1008)
        return
    # =====================================================
    qemu_ws_url = (f'ws://127.0.0.1:{vnc_wsport}/')
    # print(qemu_ws_url)
    # =====================================================
    # 7. 连接 QEMU & Browser.
    # =====================================================
    # await websocket.accept()
    try:
        await websocket.accept(subprotocol='binary')
        async with websockets.connect(
            qemu_ws_url,
            max_size=None,
            ping_interval=10,
            ping_timeout=10,
            close_timeout=5,
            open_timeout=5,
        ) as qemu_ws:
            # -------------------------------------------------
            # 浏览器 → QEMU
            async def browser_to_qemu():
                try:
                    while True:
                        message = await websocket.receive()
                        message_type = message.get('type')
                        if message_type == 'websocket.disconnect':
                            return
                        if message.get('text') is not None:
                            await qemu_ws.send(message['text'])
                        elif message.get('bytes') is not None:
                            await qemu_ws.send(message['bytes'])
                except Exception as e:
                    print(f'Browser -> QEMU: {e}')
            # -------------------------------------------------
            # QEMU → 浏览器
            async def qemu_to_browser():
                try:
                    async for message in qemu_ws:
                        if isinstance(message, bytes):
                            await websocket.send_bytes(message)
                        else:
                            await websocket.send_text(message)
                except Exception as e:
                    print(f'QEMU -> Browser: {e}')
            # -------------------------------------------------
            # 双向代理
            print('....')
            await asyncio.gather(browser_to_qemu(), qemu_to_browser(),)

        # await websocket.accept(subprotocol='binary')
        # qemu_ws = await websockets.connect(
        #     qemu_ws_url,
        #     max_size=None, ping_interval=10, ping_timeout=10, close_timeout=10, open_timeout=10,
        # )
        #
        # async def browser_to_qemu():
        #     while True:
        #         message = await websocket.receive()
        #         if message["type"] == "websocket.disconnect":
        #             return
        #         if message.get("bytes") is not None:
        #             await qemu_ws.send(message["bytes"])
        #         elif message.get("text") is not None:
        #             await qemu_ws.send(message["text"])
        #
        # async def qemu_to_browser():
        #     async for message in qemu_ws:
        #         if isinstance(message, bytes):
        #             await websocket.send_bytes(message)
        #         else:
        #             await websocket.send_text(message)
        #
        # task1 = asyncio.create_task(browser_to_qemu())
        # task2 = asyncio.create_task(qemu_to_browser())
        #
        # done, pending = await asyncio.wait([task1, task2], return_when=asyncio.FIRST_COMPLETED,)
        #
        # for task in pending:
        #     task.cancel()
        #
        # await asyncio.gather(*pending, return_exceptions=True,)
    except WebSocketDisconnect:
        print("客户端主动断开ws连接")
    except Exception as e:
        print(f'VNC proxy error: wsport={vnc_wsport}, error={e}')
    finally:
        print("Cleaning VNC connection")
        if qemu_ws:
            try:
                await qemu_ws.close()
            except Exception:
                pass
        try:
            await websocket.close()
        except Exception:
            pass
