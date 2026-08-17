from nicegui import ui, context
from auth.middleware import require_login

from i18n.lang import t

# @ui.page("/dashboard")
@require_login
def host():
    def content():
        with ui.column().classes('w-full h-full'):
            with ui.card().classes("w-60"):
                ui.label("Host")

    content()