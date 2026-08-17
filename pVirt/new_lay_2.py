from nicegui import ui

menu_data = {
    'label': '数据中心',
    'icon': 'home',
    'children': [
        {'label': 'dashboard', 'icon': 'home', 'path': '/dashboard'},
        {'label': '节点', 'icon': 'dns', 'path': '/host', 'children': [
            {'label': 'management', 'icon': 'setting', 'path': '/management'},
        ]},
        {'label': '虚拟机', 'icon': 'computer', 'path': '/vm', 'children': [
            {'label': 'pVirt-SVC-001', 'icon': 'computer', 'path': '/vm/qemu/pVirt-SVC-001'},
            {'label': 'pVirt-SVC-002', 'icon': 'computer', 'path': '/vm/qemu/pVirt-SVC-002'},
        ]},
        {'label': '存储', 'icon': 'storage', 'path': '/storage', 'children': [
            {'label': 'SVC-VMStore', 'icon': 'storage', 'path': '/datastore/SVC-VMStore'},
            {'label': 'data', 'icon': 'storage', 'path': '/datastore/data'},
        ]},
        {'label': 'SDN', 'icon': 'wifi', 'path': '/network', 'children': [
            {'label': 'qemu/nat', 'icon': 'wifi', 'path': '/sdn/qemu/nat'},
            {'label': 'virtbox/flat', 'icon': 'wifi', 'path': '/sdn/virtbox/flat'},
        ]},
    ],
}

ui_path = ['/dashboard', '/host', '/vm', '/storage', '/network']
current_path = '/storage'


def render_menu_item(item, level=0):
    children = item.get('children', [])
    path = item.get('path')
    active = path == current_path
    indent = level * 16

    if children:
        expanded = path in ui_path

        with ui.column().classes('w-full gap-0'):

            with ui.row().classes(
                'w-full items-center cursor-pointer '
                'hover:bg-gray-300 py-0.5'
            ).style(f'padding-left: {indent}px') as row:

                arrow = ui.icon(
                    'expand_more' if expanded else 'chevron_right',
                    size='16px'
                ).classes('mr-1')

                ui.icon(
                    item.get('icon', 'folder'),
                    size='17px'
                ).classes('mr-1')

                ui.label(item['label']).classes('text-sm')

            with ui.column().classes('w-full gap-0') as children_box:
                for child in children:
                    render_menu_item(child, level + 1)

            children_box.set_visibility(expanded)

            def toggle():
                nonlocal expanded
                expanded = not expanded
                children_box.set_visibility(expanded)
                arrow.name = 'expand_more' if expanded else 'chevron_right'

            row.on('click', toggle)

    else:
        with ui.row().classes(
            'w-full items-center cursor-pointer py-0.5 '
            f'{"bg-[#526674] text-white" if active else "hover:bg-gray-300"}'
        ).style(
            f'padding-left: {indent + 18}px'
        ) as row:

            ui.icon(
                item.get('icon', 'folder'),
                size='17px'
            ).classes('mr-1')

            ui.label(
                item['label']
            ).classes('text-sm')

        if path:
            row.on(
                'click',
                lambda p=path: ui.navigate.to(p)
            )


with ui.column().classes(
    'h-screen w-48 bg-gray-200 p-1 gap-0'
):
    ui.label(
        '导航'
    ).classes(
        'text-base font-bold px-2 py-1'
    )

    with ui.list().classes(
        'w-full p-0'
    ).props('dense'):
        for item in menu_data['children']:
            print(item)
            render_menu_item(item)


ui.run()