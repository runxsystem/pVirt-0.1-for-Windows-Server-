import os
import shutil
from pathlib import Path
from typing import Optional

from nicegui import ui, app, context

# ---------- 文件浏览器状态 ----------
class FileBrowserState:
    def __init__(self):
        self.base_path: Optional[Path] = None
        self.current_path: Optional[Path] = None
        self.selected: Optional[str] = None  # 当前选中项的名称（相对 current_path）

    def init(self, base: str):
        self.base_path = Path(base).resolve()
        self.current_path = self.base_path
        self.selected = None

    def list_contents(self) -> list:
        """返回当前目录下的文件和文件夹列表（不包括隐藏文件）"""
        if not self.current_path or not self.current_path.is_dir():
            return []
        items = []
        try:
            for entry in self.current_path.iterdir():
                # 忽略隐藏文件（以 . 开头）
                if entry.name.startswith('.'):
                    continue
                items.append({
                    'name': entry.name,
                    'is_dir': entry.is_dir(),
                    'path': entry,
                })
        except PermissionError:
            pass
        # 排序：目录在前，然后按名称排序
        items.sort(key=lambda x: (not x['is_dir'], x['name'].lower()))
        return items

    def get_selected_path(self) -> Optional[Path]:
        if self.selected is None:
            return None
        target = self.current_path / self.selected
        if target.exists():
            return target
        return None

    def can_go_up(self) -> bool:
        """判断是否可以返回上一级（不能超出 base_path）"""
        if self.current_path is None or self.base_path is None:
            return False
        return self.current_path != self.base_path

    # ---------- 工具函数 ----------
    def is_subpath(self, child: Path, parent: Path) -> bool:
        """判断 child 是否在 parent 目录下（包括子目录）"""
        try:
            child.resolve().relative_to(parent.resolve())
            return True
        except ValueError:
            return False

    def safe_path(self, user_path: str, base_path: Path) -> Optional[Path]:
        """将用户输入的路径限制在 base_path 内，防止目录遍历攻击"""
        try:
            p = (base_path / user_path).resolve()
            if self.is_subpath(p, base_path):
                return p
            return None
        except Exception:
            return None


# ---------- 全局状态（每个客户端独立） ----------
state = FileBrowserState()


# ---------- 第一个界面 ----------
@ui.page('/')
def index():
    ui.label('请输入起始目录路径').classes('text-h4')
    input_path = ui.input('路径', value='D:/').props('outlined')
    btn = ui.button('进入文件浏览器', on_click=lambda: go_browser())

    def go_browser():
        path_str = input_path.value.strip()
        if not path_str:
            ui.notify('请输入路径', type='warning')
            return
        try:
            p = Path(path_str).resolve()
            if not p.is_dir():
                ui.notify('路径不存在或不是目录', type='negative')
                return
        except Exception:
            ui.notify('无效路径', type='negative')
            return
        # 保存状态并跳转
        state.init(path_str)
        ui.navigate.to('/browser')

    # 按回车键触发
    input_path.on('keydown.enter', go_browser)


# ---------- 第二个界面：文件浏览器 ----------
@ui.page('/browser')
def browser_page():
    # 检查状态是否已初始化
    if state.base_path is None:
        ui.navigate.to('/')
        return

    # 构建UI
    ui.label('文件浏览器').classes('text-h4')

    # 当前路径显示
    path_label = ui.label(str(state.current_path)).classes('text-sm text-gray-600')

    # ---------- 内部函数 ----------
    def refresh_list():
        """刷新文件列表显示"""
        list_container.clear()
        if not state.current_path or not state.current_path.is_dir():
            with list_container:
                ui.label('无法访问该目录')
            return

        items = state.list_contents()

        # 显示 ".." 用于返回上一层（如果允许）
        with list_container:
            if state.can_go_up():
                with ui.row().classes('items-center cursor-pointer hover:bg-gray-100 w-full') as row:
                    ui.icon('folder', color='#E8C84A').classes('mr-2')
                    ui.label('..')
                row.on('dblclick', go_back)  # 双击返回

            # 显示文件和目录
            for item in items:
                name = item['name']
                is_dir = item['is_dir']
                with ui.row().classes(f'items-center cursor-pointer hover:bg-gray-100 w-full') as row:
                    if is_dir:
                        # 目录：使用 Win7 风格的黄色文件夹
                        ui.icon('folder', color='#E8C84A').classes('mr-2')
                    else:
                        # 文件：使用通用文件图标
                        ui.icon('insert_drive_file', color='#808080').classes('mr-2')
                    ui.label(name)
                # 单击选中
                row.on('click', lambda _, n=name: select_item(n))
                # 高亮选中项
                if state.selected == name:
                    row.classes('bg-blue-100')
                # # 双击目录则进入
                # if is_dir:
                #     row.on('dblclick', enter_directory)

        # 更新路径显示
        path_label.set_text(str(state.current_path))

    def select_item(name: str):
        state.selected = name
        refresh_list()

    def enter_directory():
        """进入子目录"""
        target = state.current_path / state.selected
        print(target)
        if target.is_dir():
            state.current_path = target
            state.selected = None
            refresh_list()

    def go_back():
        """返回上一层（如果允许）"""
        if state.can_go_up():
            state.current_path = state.current_path.parent
            state.selected = None
            refresh_list()

    def download_selected():
        """下载选中的文件（如果选中且是文件）"""
        if state.selected is None:
            ui.notify('请先选中一个文件', type='warning')
            return
        target = state.current_path / state.selected
        if not target.exists():
            ui.notify('文件不存在', type='negative')
            return
        if target.is_dir():
            ui.notify('不能下载目录', type='warning')
            return
        ui.download(target)

    async def handle_upload(e):
        # print(e)
        """上传文件到当前目录"""
        if not state.current_path:
            return
        # e 是 UploadEventArguments，包含 name, content, type 等
        file_path = state.current_path / e.file.name
        content = await e.file.read()
        try:
            with open(file_path, 'wb') as f:
                f.write(content)
            ui.notify(f'文件 {e.file.name} 上传成功', type='positive')
            upload_dialog.close()
            refresh_list()
        except Exception as ex:
            ui.notify(f'上传失败: {ex}', type='negative')

    def create_folder():
        """新建目录"""
        name = folder_name_input.value.strip()
        if not name:
            ui.notify('名称不能为空', type='warning')
            return
        # 禁止创建 ".." 或包含非法字符
        if name in ('..', '.', ''):
            ui.notify('无效名称', type='warning')
            return
        new_dir = state.current_path / name
        try:
            new_dir.mkdir(exist_ok=False)
            ui.notify(f'目录 {name} 创建成功', type='positive')
            new_folder_dialog.close()
            refresh_list()
        except FileExistsError:
            ui.notify('目录已存在', type='negative')
        except Exception as ex:
            ui.notify(f'创建失败: {ex}', type='negative')

    def delete_selected():
        """弹出确认删除对话框"""
        if state.selected is None:
            ui.notify('请先选中一个文件或目录', type='warning')
            return
        confirm_dialog.open()

    def open_directory():
        """确认删除操作"""
        if state.selected is None:
            go_back()
        else:
            target = state.current_path / state.selected
            if not target.exists():
                ui.notify('目标已不存在', type='negative')
                confirm_dialog.close()
                return
            if target.is_dir():
                state.current_path = target
                state.selected = None
                refresh_list()

    def confirm_delete():
        """确认删除操作"""
        target = state.current_path / state.selected
        if not target.exists():
            ui.notify('目标已不存在', type='negative')
            confirm_dialog.close()
            return
        try:
            if target.is_dir():
                shutil.rmtree(target, ignore_errors=False)
            else:
                target.unlink()
            ui.notify(f'已删除 {state.selected}', type='positive')
            state.selected = None
            confirm_dialog.close()
            refresh_list()
        except Exception as ex:
            ui.notify(f'删除失败: {ex}', type='negative')

    # 上传对话框
    with ui.dialog() as upload_dialog, ui.card():
        ui.label('上传文件到当前目录').classes('text-h6')
        upload = ui.upload(on_upload=handle_upload, multiple=False).props('accept="*"')
        ui.button('关闭', on_click=upload_dialog.close).props('flat')

    # 新建目录对话框
    with ui.dialog() as new_folder_dialog, ui.card():
        ui.label('新建目录名称').classes('text-h6')
        folder_name_input = ui.input('名称').props('autofocus')
        with ui.row():
            ui.button('创建', on_click=create_folder).props('color=primary')
            ui.button('取消', on_click=new_folder_dialog.close).props('flat')

    # 删除确认对话框
    with ui.dialog() as confirm_dialog, ui.card():
        ui.label('确认删除？').classes('text-h6')
        ui.label('此操作不可撤销！').classes('text-sm text-red-600')
        with ui.row():
            # ui.button('确认删除', on_click=confirm_delete, props='color=negative')
            ui.button('确认删除', on_click=confirm_delete)
            ui.button('取消', on_click=confirm_dialog.close).props('flat')

    # 工具栏
    with ui.row().classes('w-full items-center gap-2 flex-wrap'):
        ui.button('返回', on_click=go_back, icon='arrow_back').props('outline')
        ui.button('下载', on_click=download_selected, icon='download').props('outline')
        ui.button('上传', on_click=upload_dialog.open, icon='cloud_upload').props('outline')
        ui.button('打开', on_click=open_directory, icon='folder').props('outline')
        ui.button('新建', on_click=new_folder_dialog.open, icon='create_new_folder').props('outline')
        ui.button('删除', on_click=delete_selected, icon='delete').props('outline')
        ui.button('刷新', on_click=refresh_list, icon='refresh').props('outline')

    # 文件列表容器（动态刷新）
    list_container = ui.column().classes('w-full border rounded p-2 mt-2 max-h-96 overflow-auto')

    # 初始加载
    refresh_list()


# ---------- 启动应用 ----------
ui.run(storage_secret='your_secret_here')