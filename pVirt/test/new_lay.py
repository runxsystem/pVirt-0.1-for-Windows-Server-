from nicegui import ui

menu_data = {'label': '数据中心', 'icon': 'home', 'path': '/', 'children': [{'label': '节点', 'icon': 'dns', 'path': '/host', 'children': [{'label': 'dashboard', 'icon': 'home', 'path': '/dashboard'}, {'label': 'management', 'icon': 'settings', 'path': '/management'}]}, {'label': '虚拟机', 'icon': 'computer', 'path': '/vm', 'children': [{'label': 'pVirt-SVC-001', 'icon': 'computer', 'path': '/vm/qemu/pVirt-SVC-001'}, {'label': 'pVirt-SVC-002', 'icon': 'computer', 'path': '/vm/qemu/pVirt-SVC-002'}]}, {'label': '存储', 'icon': 'storage', 'path': '/storage', 'children': [{'label': 'SVC-VMStore', 'icon': 'storage', 'path': '/datastore/SVC-VMStore'}, {'label': 'data', 'icon': 'storage', 'path': '/datastore/data'}]}, {'label': 'SDN', 'icon': 'language', 'path': '/network', 'children': [{'label': 'qemu/nat', 'icon': 'wifi', 'path': '/sdn/qemu/nat'}, {'label': 'virtbox/flat', 'icon': 'wifi', 'path': '/sdn/virtbox/flat'}]}]}

ui_path = ['/dashboard', '/host', '/vm', '/storage', '/network']
current_path = '/storage'

def render_menu(items, level=0):
    for item in items:
        try:
            has_children = 'children' in item and item['children']
            path = item.get('path')
        except Exception as e:
            print("menu error", e)
            return
        if has_children:
            def select_menu(path: str):
                ui.navigate.to(path)
            with ui.expansion(text=item['label'], icon=item.get('icon'), value=False).classes('w-full bg-transparent border-0 p-0 my-0').props('dense') as uep:
                # if path in ui_path:
                #     uep.on('update:model-value', lambda p=item['path']: select_menu(p))
                render_menu(item['children'], level+1)
        else:
            is_active = (path == current_path)
            active_class = 'bg-[#526674] text-white'
            with ui.item(on_click=lambda p=path: ui.navigate.to(p) if p else None).classes(f'py-0.5 text-sm pl-{2 + level * 2}'):
                if 'icon' in item:
                    ui.icon(item['icon'], size='sm').classes('mr-1')
                ui.label(item['label'])


def render_menu_item(item, level=0):
    print(level, item)
    children = item.get('children', [])
    path = item.get('path')
    active = path == current_path

    if children:
        expanded = False if level else True
        expanded_icon = 'chevron_right' if level else 'expand_more'
        with ui.column().classes('w-full gap-0'):
            def select_menu(path: str):
                ui.navigate.to(path)
            with ui.row().classes('w-full items-center cursor-pointer hover:bg-gray-300 py-0.5').style(f'padding-left: {level * 16}px') as row:
                arrow = ui.icon(expanded_icon, size='16px').classes('mr-1')
                ui.icon(item.get('icon', 'folder'), size='17px').classes('mr-1')
                # ui.label(item['label']).classes('text-sm')
                with ui.item(on_click=lambda p=item['path']: select_menu(p)).classes('min-h-0 h-5 p-0 m-0 w-1/2'):
                    ui.label(item['label']).classes('text-sm leading-5')

            children_box = ui.column().classes('w-full gap-0')
            if level == 0:
                children_box.set_visibility(True)
            else:
                children_box.set_visibility(False)

            def toggle():
                nonlocal expanded
                expanded = not expanded
                children_box.set_visibility(expanded)
                arrow.name = 'expand_more' if expanded else 'chevron_right'

            row.on('click', toggle)

            with children_box:
                for child in children:
                    render_menu_item(child, level + 1)
    else:
        with ui.row().classes('w-full items-center cursor-pointer py-0.5 'f'{"bg-[#526674] text-white" if active else "hover:bg-gray-300"}').style(f'padding-left: {level * 16 + 22}px') as row:
            ui.icon(item.get('icon', 'folder'), size='17px').classes('mr-1')
            ui.label(item['label']).classes('text-sm')
            if path:
                row.on('click', lambda p=path: ui.navigate.to(p))

# 页面布局
with ui.column().classes('h-screen w-48 bg-gray-200 p-1 gap-0'):
    ui.label('导航').classes('text-base font-bold px-2 py-1')
    with ui.list().classes('w-full').props('dense'):
        # render_menu(menu_data['children'])
        render_menu_item(menu_data)
                        # with ui.item(on_click=lambda p=item['path']: select_menu(p)).classes('text-sm'):
                        #     ui.label(item['label']).classes('text-sm')

ui.run()