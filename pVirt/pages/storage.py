from nicegui import ui
import shutil
from auth.middleware import require_login
from i18n.lang import t
from config import HOSTNAME
from bin import store, store_dialog, file_browser, qemu_utils
from layout import pageTo

store_obj = file_browser.FileBrowser()
tainer = None

# @ui.page("/storage")
@require_login
def storage():
    with ui.card().classes("w-full"):
        ui.label(HOSTNAME + ' - ' + t("storage")).classes('text-2xl')
        # ---- 页面布局 ----
        # ui.label(t("storage")).classes("text-xl")

        # 2. 子标题 + 分段标签（模拟选项卡）
        with ui.row().classes('items-center w-full mt-2'):
            # ui.label(t("datastore")).classes('text-lg font-semibold mr-4')
            # 用按钮组模拟标签页（仅视觉，未实现切换）
            with ui.row().props('flat dense').classes('gap-0') as row_1:
                with ui.item():
                    label_1 = ui.label(t('datastore')).classes('text-[#345369]')
            with ui.row().props('flat dense').classes('gap-0') as row_2:
                with ui.item():
                    label_2 = ui.label(t('sampledata')).classes('text-[#345369]')
            # ui.button('设备', on_click=lambda: ui.notify('设备')).props('flat dense')#.classes('text-black bg-white border-l')
            # ui.button('永久内存', on_click=lambda: ui.notify('永久内存')).props('flat dense').classes('text-black bg-white border-l rounded-r')
            # ui.space()

            def set_active(active_label, inactive_label):
                if 'underline' not in active_label.classes:
                    active_label.classes.append('underline')
                if 'underline' in inactive_label.classes:
                    inactive_label.classes.remove('underline')

            label_1.on('click', lambda: set_active(label_1, label_2))
            label_2.on('click', lambda: set_active(label_2, label_1))

            row_1.on('click', lambda: pageTo.to(target=tainer, path='/storage/datastore'))
            row_2.on('click', lambda: pageTo.to(target=tainer, path='/storage/device'))
            ui.separator()

    tainer = ui.column().classes('w-full p-4 bg-white')
    pageTo.to(target=tainer, path='/storage/datastore')

# @ui.page("/storage/datastore")
@require_login
def datastore():
    with ui.column().classes("w-full h-full p-0 m-0 gap-0"):
        global_selected = None
        def delete_selected():
            nonlocal global_selected
            if not global_selected:
                ui.notify('请先选择要删除的数据存储', type='warning')
                return
            else:
                selected = global_selected[0]
            if "name" in selected:
                ds_name = selected["name"]
                ds_path = selected["path"]
                # print(ds_name)
                for vms in qemu_utils.find_qqmu_yaml():
                    if vms.startswith(ds_path):
                        ui.notify('该存储含有虚拟机', type='warning')
                        return
                store.delete(ds_name)
                ui.navigate.to('/storage.datastore')
                # t_tainer.clear()
                # with t_tainer:
                #     show_dstore_table()

        def handle_confirm(name, path):
            ds_name = name.replace(" ", "_")
            sc = store.create(ds_name, path)
            if sc:
                ui.notify(f'新建数据存储: 名称="{name}", 路径="{path}"', type='positive')
                ui.navigate.to('/storage.datastore')
                # t_tainer.clear()
                # with t_tainer:
                #     show_dstore_table()
            else:
                ui.notify(f'失败创建数据存储: 名称="{name}", 路径="{path}"', type='warning')

        def browser_datastore():
            nonlocal global_selected
            if not global_selected:
                ui.notify('请先选择要浏览的数据存储', type='warning')
                return
            else:
                selected = global_selected[0]
            if "name" in selected:
                ds_name = selected["name"]
                print('Browser for:', ds_name)
                # 发送删除请求
                pass

        def set_selected(table_selected):
            nonlocal global_selected
            global_selected = table_selected
            # print(global_selected)

        def show_dstore_table():
            # 4. 表格
            nonlocal global_selected
            columns = store.colume()
            ds_data = store.load()
            rows = []
            for ds_load in ds_data:
                rows.append(ds_data[ds_load])

            table = ui.table(columns=columns, rows=rows, row_key='name', selection="single").classes('w-full mt-4')
            # 调整列宽、样式等（可选）
            # table.props('dense bordered selection="single"')
            table.props("dense sticky-header")

            table.on_select(lambda : set_selected(table.selected))

            # 5. 底部统计
            c = len(rows)
            ui.label('累计' + " " + str(c) + " " + '项').classes('text-sm text-blue-600 mt-2')
            # 注意：如果使用 dark 主题，可额外调整颜色

        def lo_refresh():
            t_tainer.clear()
            with t_tainer:
                show_dstore_table()

        open_dialog = store_dialog.create_datastore_dialog(handle_confirm)

        # 3. 操作按钮行
        def first_button():
            with ui.row().classes('gap-2 mt-4 flex-wrap'):
                ui.button('新建数据存储', on_click=open_dialog).props('outline')
                # ui.button('数据存储浏览器', on_click=browser_datastore).props('outline')
                # ui.button('增加容量', on_click=lambda: ui.notify('增加容量')).props('outline')
                # ui.button('注册虚拟机', on_click=lambda: ui.notify('注册虚拟机')).props('outline')
                ui.button('刷新', on_click=lambda: lo_refresh).props('outline')
                # ui.button('操作', on_click=lambda: ui.notify('操作')).props('outline')
                ui.button('删除', on_click=delete_selected).props('outline')

        first_grid = ui.column().classes('w-full')
        # t_tainer = ui.column().classes('w-full flex-1 overflow-auto p-1')
        t_tainer = ui.column().classes('w-full overflow-auto p-1')

        with first_grid:
            first_button()
        with t_tainer:
            show_dstore_table()

# @ui.page("/storage/datastore/{ds_name}/browser")
@require_login
def browser_page(ds_name: str, pobj=None):
    sd_data = store.load()
    if ds_name not in sd_data.keys():
        pobj.subto("/storage") if pobj else None
        return
    # print(sd_data)
    ds_data = sd_data[ds_name]
    ds_path = ds_data["path"]
    store_obj.init(ds_path)
    #
    if store_obj.base_path is None:
        pobj.subto("/storage") if pobj else None
        return

    # 构建UI
    with ui.card().classes("w-full h-full"):
        ui.label(HOSTNAME + ' - ' + '文件浏览器').classes('text-2xl')

        # 当前路径显示
        current_path_string = str(store_obj.current_path).replace(ds_path, "").replace("\\", "/")
        path_label = ui.label(ds_name + ' : ' + current_path_string).classes('text-sm text-orange-600')

        # ---------- 内部函数 ----------
        def refresh_list():
            """刷新文件列表显示"""
            list_container.clear()
            if not store_obj.current_path or not store_obj.current_path.is_dir():
                with list_container:
                    ui.label('无法访问该目录')
                return

            items = store_obj.list_contents()

            # 显示 ".." 用于返回上一层（如果允许）
            with list_container:
                if store_obj.can_go_up():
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
                    if store_obj.selected == name:
                        row.classes('bg-blue-100')
                    # # 双击目录则进入
                    # if is_dir:
                    #     row.on('dblclick', enter_directory)

            # 更新路径显示
            current_path_string = str(store_obj.current_path).replace(ds_path, "").replace("\\", "/")
            path_label.set_text(ds_name + ' : ' + current_path_string)

        def select_item(name: str):
            store_obj.selected = name
            refresh_list()

        def enter_directory():
            """进入子目录"""
            target = store_obj.current_path / store_obj.selected
            print(target)
            if target.is_dir():
                store_obj.current_path = target
                store_obj.selected = None
                refresh_list()

        def go_back():
            """返回上一层（如果允许）"""
            if store_obj.can_go_up():
                store_obj.current_path = store_obj.current_path.parent
                store_obj.selected = None
                refresh_list()

        def download_selected():
            """下载选中的文件（如果选中且是文件）"""
            if store_obj.selected is None:
                ui.notify('请先选中一个文件', type='warning')
                return
            target = store_obj.current_path / store_obj.selected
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
            if not store_obj.current_path:
                return
            # e 是 UploadEventArguments，包含 name, content, type 等
            file_path = store_obj.current_path / e.file.name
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
            new_dir = store_obj.current_path / name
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
            if store_obj.selected is None:
                ui.notify('请先选中一个文件或目录', type='warning')
                return
            confirm_dialog.open()

        def open_directory():
            """确认删除操作"""
            if store_obj.selected is None:
                go_back()
            else:
                target = store_obj.current_path / store_obj.selected
                if not target.exists():
                    ui.notify('目标已不存在', type='negative')
                    confirm_dialog.close()
                    return
                if target.is_dir():
                    store_obj.current_path = target
                    store_obj.selected = None
                    refresh_list()

        def confirm_delete():
            """确认删除操作"""
            target = store_obj.current_path / store_obj.selected
            if not target.exists():
                ui.notify('目标已不存在', type='negative')
                confirm_dialog.close()
                return
            try:
                if target.is_dir():
                    shutil.rmtree(target, ignore_errors=False)
                else:
                    target.unlink()
                ui.notify(f'已删除 {store_obj.selected}', type='positive')
                store_obj.selected = None
                confirm_dialog.close()
                refresh_list()
            except Exception as ex:
                ui.notify(f'删除失败: {ex}', type='negative')

        def go_datastore():
            pobj.subto("/storage") if pobj else None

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
            ui.button('返回', on_click=go_datastore, icon='home').props('outline')
            ui.button('首层', on_click=go_back, icon='arrow_back').props('outline')
            ui.button('打开', on_click=open_directory, icon='folder').props('outline')
            ui.button('新建', on_click=new_folder_dialog.open, icon='create_new_folder').props('outline')
            ui.button('下载', on_click=download_selected, icon='download').props('outline')
            ui.button('上传', on_click=upload_dialog.open, icon='cloud_upload').props('outline')
            ui.button('删除', on_click=delete_selected, icon='delete').props('outline')
            ui.button('刷新', on_click=refresh_list, icon='refresh').props('outline')

        # 文件列表容器（动态刷新）
        list_container = ui.column().classes('w-full border rounded p-2 mt-2 max-h-96 overflow-auto')

        # 初始加载
        refresh_list()

@require_login
def device():
    # 3. 操作按钮行
    with ui.row().classes('gap-2 mt-4 flex-wrap'):
        # ui.button('新建数据存储', on_click=lambda: ui.notify('新建')).props('outline')
        # ui.button('数据存储浏览器', on_click=lambda: ui.notify('浏览器')).props('outline')
        # ui.button('增加容量', on_click=lambda: ui.notify('增加容量')).props('outline')
        # ui.button('注册虚拟机', on_click=lambda: ui.notify('注册虚拟机')).props('outline')
        ui.button('刷新', on_click=lambda: ui.notify('刷新')).props('outline')
        # ui.button('操作', on_click=lambda: ui.notify('操作')).props('outline')
        # ui.button('操作', on_click=lambda: ui.notify('操作')).props('outline')

    # 4. 表格
    columns = [
        {'name': 'name', 'label': '名称', 'field': 'name', 'align': 'left'},
        {'name': 'type', 'label': '驱动器类型', 'field': 'type', 'align': 'left'},
        {'name': 'capacity', 'label': '容量', 'field': 'capacity', 'align': 'right'},
        {'name': 'provisioned', 'label': '已置备', 'field': 'provisioned', 'align': 'right'},
        {'name': 'available', 'label': '可用', 'field': 'available', 'align': 'right'},
        {'name': 'storage_type', 'label': '类型', 'field': 'storage_type', 'align': 'left'},
        {'name': 'thin', 'label': '精简置备', 'field': 'thin', 'align': 'left'},
        {'name': 'access', 'label': '访问', 'field': 'access', 'align': 'left'},
    ]

    rows = [
        {'id': 0, 'name': '192.168.1.198', 'type': 'SSD', 'capacity': '1.74 TB', 'provisioned': '1.74 TB',
         'available': '1.99 GB',
         'storage_type': 'VMF56', 'thin': '受支持', 'access': '单个'},
        {'id': 2, 'name': 'datastorage_SATA8TB', 'type': '非 SSD', 'capacity': '7.28 TB', 'provisioned': '1.01 TB',
         'available': '6.27 TB',
         'storage_type': 'VMF56', 'thin': '受支持', 'access': '单个'},
    ]

    table = ui.table(columns=columns, rows=rows, row_key='name').classes('w-full mt-4')
    # 调整列宽、样式等（可选）
    table.props('dense bordered selection="single"')

    # 5. 底部统计
    c = len(rows)
    ui.label(str(c) + " " + '项').classes('text-sm text-blue-600 mt-2')

    # 注意：如果使用 dark 主题，可额外调整颜色