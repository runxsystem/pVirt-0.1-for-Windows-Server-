from nicegui import ui, context
from auth.middleware import require_login
from i18n.lang import t

# @ui.page("/management")
@require_login
def management():
    def content():
        with ui.card().classes("h-14"):
            ui.label(t("management")).classes("text-xl")

    content()