from nicegui import ui


rows = [
    {'id': 1, 'name': 'pVirt-SVC-001', 'status': 'running'},
    {'id': 2, 'name': 'pVirt-SVC-002', 'status': 'stopped'},
    {'id': 3, 'name': 'pVirt-SVC-003', 'status': 'running'},
]

columns = [
    {'name': 'name', 'label': '名称', 'field': 'name', 'align': 'left'},
    {'name': 'status', 'label': '状态', 'field': 'status', 'align': 'left'},
]


# =========================================================
# 右键菜单
# =========================================================

context_menu = ui.menu().props('auto-close')

current_vm = None


def start_vm():
    if current_vm:
        print('启动:', current_vm)


def stop_vm():
    if current_vm:
        print('关闭:', current_vm)


def restart_vm():
    if current_vm:
        print('重启:', current_vm)


def delete_vm():
    if current_vm:
        print('删除:', current_vm)


with context_menu:
    ui.menu_item('启动', on_click=start_vm)
    ui.menu_item('关闭', on_click=stop_vm)
    ui.menu_item('重启', on_click=restart_vm)
    ui.separator()
    ui.menu_item('删除', on_click=delete_vm)


# =========================================================
# 表格
# =========================================================

table = ui.table(
    columns=columns,
    rows=rows,
    row_key='id',
).props(
    'dense'
).classes(
    'w-full'
)


# =========================================================
# 左键
# =========================================================

def on_row_click(e):
    vm = e.args[1]

    print('左键:', vm)


table.on(
    'row-click',
    on_row_click
)


# =========================================================
# 右键
# =========================================================

def on_row_contextmenu(e):

    global current_vm

    # NiceGUI row-contextmenu 的参数
    row = e.args[1]

    current_vm = row

    print('右键:', row)

    # 鼠标位置
    x = e.args[0]['clientX']
    y = e.args[0]['clientY']

    # 设置菜单位置
    ui.run_javascript(
        f'''
        const menu = document.querySelector(
            '.q-menu'
        );

        if (menu) {{
            menu.style.position = 'fixed';
            menu.style.left = '{x}px';
            menu.style.top = '{y}px';
        }}
        '''
    )

    # 打开菜单
    context_menu.open()


table.on(
    'row-contextmenu',
    on_row_contextmenu
)


# =========================================================
# 页面
# =========================================================

ui.run()