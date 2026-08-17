from nicegui import ui, context
from auth.middleware import require_login

from i18n.lang import t

# @ui.page("/dashboard")
@require_login
def dashboard():
    def content():
        with ui.card().classes("h-14"):
            ui.label(t("dashboard")).classes("text-xl")
        with ui.row():
            with ui.card().classes("w-60"):
                ui.label("Virtual Machines")
                # ui.label("20").classes("text-2xl")
            with ui.card().classes("w-60"):
                ui.label("Storage")
                # ui.label("50TB").classes("text-2xl")
            with ui.card().classes("w-60"):
                ui.label("Network")
                # ui.label("10 Gbps").classes("text-2xl")

    content()