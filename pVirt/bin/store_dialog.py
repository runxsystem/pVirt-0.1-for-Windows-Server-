from nicegui import ui
import os
from pathlib import Path
import string

# ---------- 工具函数：获取所有可用盘符 ----------
def get_available_drives():
    """返回当前系统中可访问的逻辑驱动器列表（如 ['C:', 'D:', 'E:']）"""
    drives = []
    for letter in string.ascii_uppercase:
        drive = f"{letter}:"
        # 尝试列出根目录，判断盘符是否可用
        try:
            if os.path.exists(drive):
                # 进一步尝试列出内容（有些盘符存在但无权限）
                os.listdir(drive + '/')
                drives.append(drive)
        except (PermissionError, OSError):
            # 存在但无权限访问的盘符不加入列表
            pass
    drives.reverse()
    return drives

# ---------- 目录浏览器状态（支持多盘符） ----------
class DirBrowser:
    def __init__(self):
        self.drives = get_available_drives()
        # 默认选中第一个可用盘符，如果没有则默认 C:
        self.current_drive = self.drives[0] if self.drives else 'C:'
        self.current_path = Path(self.current_drive + '/')
        self.selected_path = None
        self.folder_items = []

    def set_drive(self, drive: str):
        """切换到指定盘符（如 'D:'）"""
        if drive not in self.drives:
            return
        self.current_drive = drive
        self.current_path = Path(drive + '/')
        self.selected_path = None
        self.update_list()

    def update_list(self):
        """刷新当前目录下的子目录列表（只显示文件夹）"""
        try:
            items = []
            for item in self.current_path.iterdir():
                if item.is_dir():
                    items.append(item)
            self.folder_items = sorted(items, key=lambda p: p.name.lower())
        except (PermissionError, OSError):
            self.folder_items = []

    def go_up(self):
        """返回上一级目录（如果已在根目录则无变化）"""
        parent = self.current_path.parent
        if parent != self.current_path:  # 防止根目录死循环
            self.current_path = parent
            self.update_list()
            self.selected_path = None

    def enter_folder(self, folder_name: str):
        """进入子目录"""
        new_path = self.current_path / folder_name
        if new_path.is_dir():
            self.current_path = new_path
            self.update_list()

    def new_folder(self, name: str):
        """在当前目录下新建文件夹"""
        new_path = self.current_path / name
        try:
            new_path.mkdir(exist_ok=False)
            self.update_list()
            return True
        except Exception as e:
            ui.notify(f'创建失败: {e}', type='negative')
            return False

# ---------- 创建对话框 ----------
def create_datastore_dialog(on_confirm):
    # print("def create_datastore_dialog(on_confirm):", on_confirm)
    browser = DirBrowser()
    browser.update_list()

    with ui.dialog() as dialog, ui.card().classes('w-[650px]'):
        ui.label('新建数据存储').classes('text-h5')

        # 名称输入
        name_input = ui.input('数据存储名称').props('outlined')

        # 盘符选择 + 路径显示 + 操作按钮
        with ui.row().classes('items-center w-full gap-2'):
            # 盘符下拉框
            drive_select = ui.select(
                options={drive: drive for drive in browser.drives},
                value=browser.current_drive,
                on_change=lambda e: on_drive_change(e.value)
            ).classes('w-20').props('dense')

            path_label = ui.label(str(browser.current_path)).classes('text-sm text-gray-600 flex-1')
            ui.button('上一级', on_click=lambda: go_up_and_refresh()).props('flat')
            ui.button('刷新', on_click=lambda: refresh_current()).props('flat')
            ui.button('新建文件夹', on_click=lambda: show_new_folder_dialog()).props('flat')

        # 目录列表（滚动区域）
        dir_list = ui.column().classes('w-full max-h-64 overflow-auto border p-2')

        # 当前选中的路径（用于确认）
        selected_label = ui.label('未选择').classes('text-sm text-blue-600')

        # ---------- 内部函数 ----------
        def refresh_ui():
            """刷新界面：更新路径显示、目录列表、选中状态"""
            path_label.set_text(str(browser.current_path))
            dir_list.clear()
            with dir_list:
                for item in browser.folder_items:
                    with ui.row().classes('items-center w-full cursor-pointer hover:bg-gray-100') as row:
                        ui.icon('folder', size='sm').classes('mr-2')
                        ui.label(item.name)
                    row.on('click', lambda _, p=item: select_path(p))
                    row.on('dblclick', lambda _, p=item: enter_and_refresh(p))
            if browser.selected_path:
                selected_label.set_text(f'已选: {browser.selected_path}')
            else:
                selected_label.set_text('未选择')

        def select_path(path: Path):
            browser.selected_path = path
            refresh_ui()

        def enter_and_refresh(path: Path):
            browser.enter_folder(path.name)
            browser.selected_path = browser.current_path
            refresh_ui()

        def go_up_and_refresh():
            browser.go_up()
            refresh_ui()

        def refresh_current():
            browser.update_list()
            refresh_ui()

        def on_drive_change(drive: str):
            browser.set_drive(drive)
            # 更新下拉框显示
            drive_select.value = drive
            refresh_ui()

        def show_new_folder_dialog():
            with ui.dialog() as sub_dialog, ui.card():
                ui.label('新建文件夹')
                folder_name_input = ui.input('文件夹名称').props('autofocus')
                with ui.row():
                    ui.button('创建', on_click=lambda: do_create())
                    ui.button('取消', on_click=sub_dialog.close)

                def do_create():
                    name = folder_name_input.value.strip()
                    if not name:
                        ui.notify('名称不能为空', type='warning')
                        return
                    if browser.new_folder(name):
                        sub_dialog.close()
                        refresh_current()
            sub_dialog.open()

        def confirm():
            name = name_input.value.strip()
            if not name:
                ui.notify('请输入数据存储名称', type='warning')
                return
            if not browser.selected_path:
                ui.notify('请选择一个目录', type='warning')
                return
            dialog.close()
            on_confirm(name, str(browser.selected_path))

        with ui.row().classes('w-full justify-end gap-2 mt-4'):
            ui.button('取消', on_click=dialog.close).props('flat')
            ui.button('确认', on_click=confirm).props('color=')

        refresh_ui()

    # 返回打开对话框的函数
    def open_dialog():
        # 每次打开时重置到第一个可用盘符的根目录（可自定义）
        if browser.drives:
            browser.current_drive = browser.drives[0]
            browser.current_path = Path(browser.current_drive + '/')
        else:
            # return None
            # 如果没有盘符（极少发生），回退到 C:
            browser.current_drive = 'C:'
            browser.current_path = Path('C:\\')
        browser.selected_path = None
        browser.update_list()
        refresh_ui()
        name_input.set_value('')
        # 同步下拉框的值
        drive_select.value = browser.current_drive
        dialog.open()

    return open_dialog

# ---------- 使用示例 ----------

def test():
    ui.label('欢迎使用 NiceGUI 新建数据存储示例').classes('text-h4')

    def handle_confirm(name, path):
        ui.notify(f'新建数据存储: 名称="{name}", 路径="{path}"', type='positive')

    open_dialog = create_datastore_dialog(handle_confirm)
    ui.button('新建数据存储', on_click=open_dialog).props('outline')
