
import asyncio
import platform
import uvicorn

from fastapi import FastAPI
from nicegui import ui, app, context

from auth.session import get_session
from auth.login import login_page
from layout.layouts import layouts

asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
xapp = FastAPI()


# # pages:
# import pages.api
# import pages.dashboard
# import pages.management
# import pages.storage
# import pages.network
# import pages.guest
# import pages.host
import pages.novnc

app.add_static_files("/static", "static")
# app.add_static_files("/novnc", "novnc")
import os
noVNC_dir = os.path.join(os.path.dirname(__file__), "novnc")
app.add_static_files("/novnc", noVNC_dir)


@ui.page("/")
def index():
    sid = context.client.request.session["id"]
    if get_session(sid):
        # ui.label("dashboard.").classes("text-h5")
        # ui.navigate.to("/host")
        layouts()
    else:
        login_page()

# ui.run(
#     # app=appx,
#     port=5180,
#     title="pVirt",
#     storage_secret="pvirt-secret-key-2026")

if platform.system() == 'Windows':
    ui.run_with(
        app=xapp,
        title="pVirt",
        storage_secret="pvirt-secret-key-2026")

    if __name__ in {"__main__", "__mp_main__"}:
        uvicorn.run(xapp, host="0.0.0.0", port=5180, log_level="info")
        """
        级别 (Level)	说明
        'critical'	仅记录导致程序中止的严重错误。
        'error'	记录请求失败、异常等错误信息。
        'warning'	记录警告信息，以及一些非关键性问题。
        'info'	默认值。记录常规信息，如服务器启动/停止、每个HTTP请求的访问日志等。
        'debug'	输出最详细的日志，包括调试信息，用于开发阶段排查问题。
        """