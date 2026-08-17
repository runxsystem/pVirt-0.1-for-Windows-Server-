from nicegui import ui

@ui.page('/')
def page1():
    with ui.row():
        ui.label('磁盘:').classes('text-xs font-bold text-black')
        with ui.label().classes('text-xs font-bold text-blue').on('click', lambda: print("label1")):
            ui.icon('add', color='primary', size='xs')
        ui.label('+').classes('text-xs font-bold text-blue').on('click', lambda: print("label2"))
        ui.link('+').props('flat dense').classes('text-xs font-bold text-blue').on('click', lambda: print("label3"))
        # with ui.icon('add'):
        #     ui.link('+').props('flat dense').classes('bg-white border-0 text-m')
        with ui.link().props('flat dense').classes('bg-white border-0 text-sm') as link1:
            ui.icon('add')

        link1.on('click', lambda: print("link"))
        ui.button('小按钮', on_click=lambda: ui.notify('点击')) \
            .props('flat dense') \
            .classes('bg-white text-black border-0 text-xs')

ui.run()