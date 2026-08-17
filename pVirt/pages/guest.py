from nicegui import ui, app, context
from auth.middleware import require_login
from i18n.lang import t
from config import HOSTNAME, memory_test
from bin import store, qemu_utils
from bin import qemu_utils
from layout import pageTo
from pages.api import qemu_action
import random, json, psutil, re, time
import asyncio
import threading

# @ui.page("/vm")
@require_login
def virtual():
    with ui.card().classes("w-full"):
        ui.label(HOSTNAME + ' - ' + t("vm")).classes('text-2xl')
        with ui.row().classes('items-center w-full mt-2'):
            # ui.label(t("datastore")).classes('text-lg font-semibold mr-4')
            # 用按钮组模拟标签页（仅视觉，未实现切换）
            with ui.row().props('flat dense').classes('gap-0') as row_1:
                with ui.item():
                    label_1 = ui.label("QEMU" + t('vm')).classes('text-[#345369]')
            with ui.row().props('flat dense').classes('gap-0') as row_2:
                with ui.item():
                    label_2 = ui.label('VirtBox' + t('vm')).classes('text-[#345369]')
            def set_active(active_label, inactive_label):
                if 'underline' not in active_label.classes:
                    active_label.classes.append('underline')
                if 'underline' in inactive_label.classes:
                    inactive_label.classes.remove('underline')

            label_1.on('click', lambda: set_active(label_1, label_2))
            label_2.on('click', lambda: set_active(label_2, label_1))

            row_1.on('click', lambda: pageTo.to(target=tainer, path='/vm/qemu'))
            row_2.on('click', lambda: pageTo.to(target=tainer, path='/vm/virtbox'))
            ui.separator()

    tainer = ui.column().classes('w-full p-4 bg-white')
    pageTo.to(target=tainer, path='/vm/qemu')


@require_login
def qemuvm():
    with ui.column().classes("w-full h-full p-0 m-0 gap-0"):
        # 工具栏
        def table_refresh():
            if vm_tainer:
                vm_tainer.clear()
                info_tainer.clear()
                with vm_tainer:
                    # print('refresh')
                    create_table()

        def select_refresh(infos):
            info_tainer.clear()
            if infos:
                with info_tainer:
                    vmdefine = infos['define']

        def vm_action(f: str, v: dict):
            drt = qemu_action({'action': f, 'qemu': v})
            if (f == 'console') and drt:
                if 'vnc_websocket_port' in drt.keys():
                    ws_port = drt['vnc_websocket_port']
                    purl = f'/novnc/vnc.html?path=qemu/vnc/{ws_port}&autoconnect=1&port=5180'
                    ui.run_javascript(f'window.open("{purl}", "_blank")')
            if (f == 'delete') and drt:
                ui.navigate.to('/vm.qemu')
            time.sleep(1)
            table_refresh()

        with ui.row().classes("w-full items-center compact-gap"):
            # ---------- 创建多步骤对话框 ----------
            def create_vm_wizard(on_finish):
                """
                返回打开向导的函数
                :param on_finish: 提交回调，接收参数字典
                """
                # ---------- 模拟数据 ----------
                PHYSICAL_CPU_TOTAL = psutil.cpu_count(logical=True)
                if memory_test:
                    AVAILABLE_MEMORY_GB = 16
                else:
                    mem = psutil.virtual_memory()
                    AVAILABLE_MEMORY_GB = mem.available // (1024**3)
                STORAGE_LIST = store.load_info1()
                ISO_LIST = store.find_iso()
                EXISTING_QEMUS = qemu_utils.find_qemu_names()
                EXISTING_DISKS = []
                NETWORKS = ['VM Network', 'Management Network', 'Storage Network']

                # 步骤定义
                steps = [
                    {'title': '1选择启动模式', 'icon': 'create_new_folder'},
                    {'title': '2选择名称和客户机操作系统', 'icon': 'computer'},
                    {'title': '3选择存储', 'icon': 'storage'},
                    {'title': '4自定义设置', 'icon': 'settings'},
                    {'title': '5即将完成', 'icon': 'check_circle'},
                ]
                current_step = 0  # 0-based

                # 存储所有配置数据
                config_mode = {
                    'create_type': '',  # 'typical' or 'custom' /# 'bios' or 'uefi'
                    'machine': '',
                    'architecture': '',
                    'name': '',
                    'os_family': 'Other',
                    'os_version': '',
                    'storage': None,
                    'cpu_sockets': 1,
                    'cpu_cores': 1,
                    'memory': 1,
                    'memory_unit': 'MB',
                    'disks': [],  # list of {'mode': 'virtio', 'size_gb': 10, 'existing': None/path}
                    'networks': [],
                    'network_adapter': 'virtio',
                    'network_mode': 'user',
                    'cdroms': [],
                    'cdrom': None,  # ISO path or 'host_device'
                    'cdrom_file': None,
                    'boot_mode': '',
                    'ide': 0,
                }

                config = {}

                os_familys = ['Windows', 'Linux', 'Other']
                os_versions = {
                    "Windows": [
                        "Microsoft MS-DOS",
                        "Microsoft Small Business Server 2003",
                        "Microsoft Windows 10",
                        "Microsoft Windows 11",
                        "Microsoft Windows 12",
                        "Microsoft Windows 2000",
                        "Microsoft Windows 2000 Professional",
                        "Microsoft Windows 2000 Server",
                        "Microsoft Windows 3.1",
                        "Microsoft Windows 7",
                        "Microsoft Windows 8.x",
                        "Microsoft Windows 95",
                        "Microsoft Windows 98",
                        "Microsoft Windows NT",
                        "Microsoft Windows Vista",
                        "Microsoft Windows XP Professional",
                        "Microsoft Windows Server 2003",
                        "Microsoft Windows Server 2003 Datacenter",
                        "Microsoft Windows Server 2003 Datacenter",
                        "Microsoft Windows Server 2003 Standard",
                        "Microsoft Windows Server 2003 Standard",
                        "Microsoft Windows Server 2003 Web Edition",
                        "Microsoft Windows Server 2008",
                        "Microsoft Windows Server 2008 R2",
                        "Microsoft Windows Server 2012",
                        "Microsoft Windows Server 2012 R2",
                        "Microsoft Windows Server 2016",
                        "Microsoft Windows Server 2019",
                        "Microsoft Windows Server 2022",
                        "Microsoft Windows Server 2025"
                    ],
                    "Linux": [
                        "AlmaLinux",
                        "Amazon Linux 2",
                        "Amazon Linux 3",
                        "Asianux 3",
                        "Asianux 4",
                        "Asianux 7",
                        "CentOS 4/5",
                        "CentOS 6",
                        "CentOS 7",
                        "CentOS 8",
                        "CentOS 9",
                        "CoreOS Linux",
                        "Debian GNU/Linux 10",
                        "Debian GNU/Linux 11",
                        "Debian GNU/Linux 12",
                        "Debian GNU/Linux 4",
                        "Debian GNU/Linux 5",
                        "Debian GNU/Linux 6",
                        "Debian GNU/Linux 7",
                        "Debian GNU/Linux 8",
                        "Debian GNU/Linux 9",
                        "MIRACLE LINUX 8",
                        "Novell Open Enterprise Server",
                        "Oracle Linux 4/5",
                        "Oracle Linux 6",
                        "Oracle Linux 7",
                        "Oracle Linux 8",
                        "Oracle Linux 9",
                        "Red Hat Enterprise Linux 2.1",
                        "Red Hat Enterprise Linux 3",
                        "Red Hat Enterprise Linux 4",
                        "Red Hat Enterprise Linux 5",
                        "Red Hat Enterprise Linux 6",
                        "Red Hat Enterprise Linux 7",
                        "Red Hat Enterprise Linux 8",
                        "Red Hat Enterprise Linux 9",
                        "Red Hat Fedora",
                        "Rocky Linux",
                        "SUSE Linux Enterprise 10",
                        "SUSE Linux Enterprise 11",
                        "SUSE Linux Enterprise 12",
                        "SUSE Linux Enterprise 15",
                        "SUSE Linux Enterprise 16",
                        "SUSE Linux Enterprise 8/9",
                        "SUSE openSUSE",
                        "Ubuntu Linux",
                        "VMware CRX Pod 1",
                        "VMware Photon OS",
                        "其他 2.4.x Linux",
                        "其他 2.6.x Linux",
                        "其他 3.x Linux",
                        "其他 4.x Linux",
                        "其他 5.x Linux",
                        "其他 6.x 或更高版本 Linux",
                        "其他 Linux"
                    ],
                    "Other": [
                        "FreeBSD 11",
                        "FreeBSD 12",
                        "FreeBSD 13",
                        "FreeBSD 14 或更高版本",
                        "FreeBSD Pre-11 版本",
                        "IBM OS/2",
                        "Novell NetWare 5.1",
                        "Novell NetWare 6.x",
                        "Oracle Solaris 10",
                        "Oracle Solaris 11",
                        "SCO OpenServer 5",
                        "SCO OpenServer 6",
                        "SCO UnixWare 7",
                        "Serenity Systems eComStation 1",
                        "Serenity Systems eComStation 2",
                        "Sun Microsystems Solaris 8",
                        "Sun Microsystems Solaris 9",
                        "VMware ESX 4.x",
                        "VMware ESXi 5.x",
                        "VMware ESXi 6.0",
                        "VMware ESXi 6.x",
                        "VMware ESXi 7.x",
                        "VMware ESXi 8.0 或更高版本",
                        "Other"
                    ]
                }
                os_adapters = ["virtio", "e1000", "i82559c", "rtl8139", "vmxnet3"]

                # 磁盘条目管理
                # disk_entries = []  # list of UI elements

                # ---------- 步骤内容 ----------
                def render_step1():
                    ui.label('选择启动模式').classes('text-sm font-bold text-black')
                    with ui.row().classes('gap-4'):
                        radio = ui.radio(['x86_64', 'aarch64'], value='x86_64').props('dense inline').classes('text-xs text-black')
                        # 双向绑定：radio 改变时自动同步到 config
                        radio.bind_value_to(config, 'architecture')
                        ui.separator()
                    with ui.row().classes('gap-4'):
                        radio = ui.radio(['BIOS', 'UEFI'], value='BIOS').props('dense inline').classes('text-xs text-black')
                        # 双向绑定：radio 改变时自动同步到 config
                        radio.bind_value_to(config, 'boot_mode')

                def render_step2():
                    ui.label('名称和客户机操作系统').classes('text-sm font-bold text-black')
                    name_input = ui.input('虚拟机名称', value=config['name']).props(
                        'outlined dense').classes('w-full text-black')
                    name_input.on('change', lambda: config.update(name=name_input.value))

                    # with ui.row().classes('gap-2'):
                    def family_changed(e):
                        """
                        OS Family变化事件
                        """
                        family = e.value
                        config["os_family"] = family
                        # 更新版本列表
                        version_select.set_options(os_versions[family])
                        # 默认选择第一个
                        version_select.value = os_versions[family][0]
                        config["os_version"] = version_select.value

                    def version_changed(e):
                        """
                        OS Version变化事件
                        """
                        config["os_version"] = e.value

                    # ui.label("Operating System").classes("text-sm font-bold text-black")
                    ui.label('客户机操作系统:').classes('text-xs text-black')
                    family_select = ui.select(os_familys, label="OS Family", ).props("dense outlined").classes("w-full text-black")
                    version_select = ui.select(os_versions[config["os_family"]],label="OS Version", ).props("dense outlined").classes("w-full text-black")

                    family_select.on_value_change(family_changed)
                    version_select.on_value_change(version_changed)

                def render_step3():
                    ui.label('选择存储单元').classes('text-sm font-bold  text-black')
                    columns = [
                        {"name": "label", "label": "名称/标签", "field": "label", 'align': 'left'},
                        {"name": "free", "label": "剩余(GB)", "field": "free", 'align': 'center'},
                        {"name": "total", "label": "容量(GB)", "field": "total", 'align': 'center'},
                    ]

                    def selection_st(e):
                        if len(e.selection) == 1:
                            return e.selection[0]["label"]
                        return None

                    table = ui.table(
                        columns=columns,
                        rows=STORAGE_LIST,
                        row_key="label",
                        selection="single",
                        on_select=lambda e: config.update(storage=selection_st(e))
                    ).classes("w-full text-left")
                    table.props("dense sticky-header text-left")

                def render_step4():
                    selected_store = {}
                    for dst_tmp in STORAGE_LIST:
                        if dst_tmp['label'] == config['storage']:
                            selected_store = dst_tmp.copy()
                            break
                    # 辅助函数
                    def update_cpu(s, c):
                        config['cpu_sockets'] = int(s or 1)
                        config['cpu_cores'] = int(c or 1)
                        total_label.set_text(str(config['cpu_sockets'] * config['cpu_cores']))

                    # 刷新显示函数
                    def delete_seleced_newdisk(d):
                        if d['mode'] == 'IDE':
                            config['ide'] -= 1
                        config['disks'].remove(d)
                        refresh_disk_display()

                    def refresh_disk_display():
                        datastore_display_free.clear()
                        disk_display_container.clear()
                        disk_container.clear()
                        with datastore_display_free:
                            dsk_alls = 0
                            for dsk_ntmp in config['disks']:
                                dsk_alls += dsk_ntmp['size']
                            free_local = int(selected_store['free']) - int(dsk_alls)
                            ui.label(f"数据存储: {selected_store['label']} 剩余容量 {free_local} GB.").classes('orange-400 text-sm w-full text-orange-400')
                        with disk_display_container:
                            for disk in config['disks']:
                                with ui.row().classes('items-center gap-2 bg-grey-200 p-1 rounded w-full text-blue-900'):
                                    ui.label(f"序号: {disk['id']}").classes('font-bold text-sm')
                                    ui.label(f"模式: {disk['mode']}").classes('font-bold text-sm')
                                    ui.label(f"大小: {disk['size']} GB").classes('font-bold text-sm')
                                    ui.button(icon='delete', on_click=lambda : delete_seleced_newdisk(disk)).props('dense flat').classes('text-red-400')

                    def add_disk_entry():
                        with disk_container:
                            with ui.row().classes('items-center gap-1 bg-blue-grey-800 p-1 rounded w-full text-black') as row:
                                if config['architecture'] == 'x86_64':
                                    mode_sets = ['IDE', 'SCSI', 'SATA', 'VirtIO']
                                    if len([n['mode'] for n in config['disks'] if n['mode'] == 'IDE']) >= 2:
                                        mode_sets.remove('IDE')
                                    if len([n['mode'] for n in config['disks'] if n['mode'] == 'SATA']) >= 24:
                                        mode_sets.remove('SATA')
                                    mode = ui.select(mode_sets, value='IDE').props('dense outlined').classes('w-32')
                                else:
                                    mode = ui.select(['SCSI'], value='SCSI').props('dense outlined').classes('w-32')
                                size = ui.number(value=10, min=1, max=1000, step=1).props('dense outlined').classes('w-16')
                                ui.label('GB').classes('text-xs')

                                def delete_this():
                                    row.delete()

                                def click_entry():
                                    store_tmp1 = config['storage']
                                    max_size = 0
                                    dsk_alls = 0
                                    for dst_tmp in STORAGE_LIST:
                                        if dst_tmp['label'] == store_tmp1:
                                            max_size = dst_tmp['free']
                                            break
                                    disks_tmp = config['disks']
                                    for ntmp in disks_tmp:
                                        dsk_alls += ntmp['size']
                                    # print(max_size, size.value, dsk_alls)
                                    if (size.value + dsk_alls) >= max_size:
                                        ui.notify('虚拟磁盘容量大于存储剩余可用容量.', type='warning')
                                    else:
                                        ide_ct = [n['mode'] for n in config['disks'] if n['mode'] == 'IDE']
                                        if (len(ide_ct) < 2) or (mode.value != 'IDE'):
                                            disks_tmp.append({
                                                "id": len(disks_tmp),
                                                "new": True,
                                                'mode': mode.value,
                                                'size': size.value
                                            })
                                            config.update(disks=disks_tmp.copy())
                                            config['ide'] += 1
                                        else:
                                            ui.notify('只能添加2块IDE磁盘.', type='warning')
                                    refresh_disk_display()

                                ui.button(icon='close', on_click=delete_this).props('dense flat').classes('text-red-400')
                                ui.button(icon='check', on_click=click_entry).props('dense flat').classes('text-green-400')

                    def delete_newadapters(n):
                        config['networks'].remove(n)
                        refresh_adapter_display()

                    def refresh_adapter_display():
                        adapter_display_container.clear()
                        adapter_container.clear()
                        for adap in config['networks']:
                            with adapter_display_container:
                                with ui.row().classes('items-center gap-2 bg-grey-200 p-1 rounded w-full text-blue-900'):
                                    ui.label(f"序号: {adap['id']}").classes('font-bold text-sm')
                                    ui.label(f"模式: {adap['mode']}").classes('font-bold text-sm')
                                    ui.button(icon='delete', on_click=lambda : delete_newadapters(adap)).props('dense flat').classes('text-red-400')

                    def add_adapter_entry():
                        with adapter_container:
                            with ui.row().classes('items-center gap-1 bg-blue-grey-800 p-1 rounded w-full text-black') as n_row:
                                # if config['architecture'] == 'x86_64':
                                #     ui.label('适配器类型:').classes('text-xs font-bold w-24')
                                #     x_adapters = os_adapters
                                #     # net_select = ui.select(os_adapters).props('dense outlined').classes('w-32 text-black')
                                #     # selected_adapter = net_select.on_value_change(lambda e: e.value)
                                # else:
                                #     config['network_adapter'] = 'i82559c'
                                #     ui.label('网络适配器: AArch64架构默认提供i82559c网络适配器.').classes('text-xs font-bold w-full')
                                #     x_adapters = ["e1000e"]
                                #     # net_select = ui.select(["e1000e"]).props('dense outlined').classes('w-32 text-black')
                                #
                                # net_select = ui.select(x_adapters).props('dense outlined').classes('w-48 text-black')
                                # # net_select.on_value_change()

                                ui.label('适配器类型:').classes('text-xs font-bold w-24')
                                net_select = ui.select(os_adapters).props('dense outlined').classes('w-48 text-black')

                                def ndelete_this():
                                    n_row.delete()

                                def nclick_entry():
                                    ndelete_this()
                                    if net_select.value:
                                        ns_id = len(config['networks'])
                                        config['networks'].append(
                                            {
                                                'id': ns_id,
                                                'name': 'network-adapter',
                                                'groupport': 'user',
                                                'mode': config["network_adapter"]
                                            }.copy()
                                        )
                                        refresh_adapter_display()

                                ui.button(icon='close', on_click=ndelete_this).props('dense flat').classes('text-red-400')
                                ui.button(icon='check', on_click=nclick_entry).props('dense flat').classes('text-green-400')

                    def exsit_disk_entry(container):
                        # 创建一行，并获取 row 对象
                        with container:
                            with ui.row().classes('items-center gap-1 bg-blue-grey-800 p-1 rounded w-full') as row:
                                existing = ui.checkbox('现有磁盘').classes('text-xs')
                                existing_select = ui.select(
                                    options={d['label']: d['path'] for d in EXISTING_DISKS},
                                    value=None
                                ).props('dense outlined').classes('w-32 text-black')
                                existing_select.visible = False

                                # 切换现有磁盘显示
                                def toggle_existing(checked):
                                    existing_select.visible = checked
                                    if checked and existing_select.value:
                                        for d in EXISTING_DISKS:
                                            if d['path'] == existing_select.value:
                                                pass
                                                break

                                existing.on('change',
                                            lambda e, checked=existing.value: toggle_existing(checked))

                                # 删除按钮（使用 entry 和 row）
                                def delete_this():
                                    # 从 container 中移除行
                                    row.delete()  # 或 container.remove(row)

                                del_btn = ui.button(icon='delete', on_click=delete_this).props(
                                    'dense flat').classes('text-red-400')

                    def adapter_submit():
                        ns_id = len(config['networks'])
                        if config["network_adapter"]:
                            config['networks'].append(
                                {'id': ns_id, 'name': 'network-adapter', 'mode': config["network_adapter"]}.copy()
                            )
                        print(config['networks'])
                        # refresh_adapter_display()

                    def adapter_changed(e):
                        config["network_adapter"] = e.value


                    def delete_seleced_cdrom(d):
                        config['cdroms'].remove(d)
                        refresh_cdrom_display()

                    def refresh_cdrom_display():
                        cdrom_display.clear()
                        cdrom_selectr.clear()
                        for cdrom in config['cdroms']:
                            with cdrom_display:
                                with ui.row().classes('items-center gap-2 bg-grey-200 p-1 rounded w-full text-blue-900'):
                                    ui.label(f"序号: {cdrom['id']}").classes('font-bold text-sm')
                                    ui.label(f"模式: {cdrom['mode']}").classes('font-bold text-sm')
                                    ui.label(f"对象: {cdrom['path']}").classes('font-bold text-sm')
                                    ui.button(icon='delete', on_click=lambda : delete_seleced_cdrom(cdrom)).props('dense flat').classes('text-red-400')

                    def add_cdrom_entry():
                        with cdrom_selectr:
                            with ui.row() as c_row:
                                iso_set = ui.select(options={iso['file'] : iso['path'] for iso in ISO_LIST}).props('dense outlined').classes('w-48 text-black')
                                if config['architecture'] == 'x86_64':
                                    mode_sets = ['IDE', 'SATA', 'SCSI']
                                    if len([n['mode'] for n in config['cdroms'] if n['mode'] == 'IDE']) >= 2:
                                        mode_sets.remove('IDE')
                                    if len([n['mode'] for n in config['cdroms'] if n['mode'] == 'SATA']) >= 8:
                                        mode_sets.remove('SATA')
                                    if len([n['mode'] for n in config['cdroms'] if n['mode'] == 'SCSI']) >= 32:
                                        mode_sets.remove('SCSI')
                                    mode = ui.select(mode_sets, value='IDE').props('dense outlined').classes('w-32')
                                else:
                                    mode = ui.select(['SCSI'], value='SCSI').props('dense outlined').classes('w-full')

                                def cdelete_this():
                                    c_row.delete()

                                def cclick_entry():
                                    if iso_set.value:
                                        cdelete_this()
                                        iso_file = iso_set.value
                                        iso_path = [iso['path'] for iso in ISO_LIST if iso['file'] == iso_file].pop()
                                        if iso_set.value in [n['file'] for n in config['cdroms']]:
                                            ui.notify(f'CD/DVD 对象{iso_path}被重复选择.', type='warning')
                                        else:
                                            config['cdroms'].append(
                                                {
                                                    'id': len(config['cdroms']),
                                                    'path': iso_path,
                                                    'file': iso_file,
                                                    'mode': mode.value,
                                                }.copy())
                                            refresh_cdrom_display()

                                ui.button(icon='close', on_click=cdelete_this).props('dense flat').classes('text-red-400')
                                ui.button(icon='check', on_click=cclick_entry).props('dense flat').classes('text-green-400')

                    def cdrom_changed(e):
                        # print(e.value)
                        config["cdrom"] = e.value

                    def memunit_changed(e):
                        # print(e.value)
                        config["memory_unit"] = e.value

                    ui.label('自定义设置').classes('text-sm font-bold text-black')
                    # CPU
                    with ui.row().classes('items-center gap-1 text-black'):
                        ui.label('CPU:').classes('text-xs font-bold w-24')
                        sockets = ui.number(label='sockets', value=config['cpu_sockets'], min=1, step=1).props('dense outlined').classes('w-24 text-black')
                        cores = ui.number(label='cores', value=config['cpu_cores'], min=1, step=1).props('dense outlined').classes('w-24 text-black')
                        ui.label('(总数: ').classes('text-xs')
                        total_label = ui.label(str(config['cpu_sockets'] * config['cpu_cores'])).classes('text-xs font-bold')
                        ui.label(f' / {PHYSICAL_CPU_TOTAL})').classes('text-xs')
                        sockets.on("change", lambda e: update_cpu(sockets.value, cores.value))
                        cores.on("change", lambda e: update_cpu(sockets.value, cores.value))
                    # 内存
                    with ui.row().classes('items-center gap-1 text-black'):
                        ui.label('内存:').classes('text-xs font-bold w-24')
                        mem_val = ui.number(value=config['memory'], min=1, step=1).props('dense outlined').classes('w-24 text-black')
                        mem_unit = ui.select(['MB', 'GB'], value=config['memory_unit']).props('dense outlined').classes('w-24 text-black')
                        ui.label(f'(可用 {AVAILABLE_MEMORY_GB} GB)').classes('text-xs text-gray-400')
                        mem_val.on("change", lambda e: config.update(memory=mem_val.value))
                        mem_unit.on_value_change(memunit_changed)

                    # 磁盘区域
                    with ui.row():
                        ui.label('磁盘:').classes('text-xs font-bold text-black')
                        with ui.label().classes('text-xs font-bold text-blue').on('click', lambda: add_disk_entry()):
                            ui.icon('add', color='primary', size='xs')
                        # ui.label('磁盘:').classes('text-xs font-bold text-black')
                        # add_disk_btn = ui.button(icon='add', on_click=lambda: add_disk_entry(disk_container)).props('dense outline').classes('text-sm text-black')
                    disk_display_container = ui.column().classes('w-full gap-1 mt-2 text-black')  # 显示已保存的磁盘
                    datastore_display_free = ui.column().classes('w-full gap-1 text-orange-400')
                    disk_container = ui.column().classes('w-full gap-1 text-black')  # 用于添加新磁盘的编辑行

                    refresh_disk_display()

                    # 网络适配器
                    with ui.row():
                        ui.label('网络适配器:').classes('text-xs font-bold text-black')
                        with ui.label().classes('text-xs font-bold text-blue').on('click', lambda: add_adapter_entry()):
                            ui.icon('add', color='primary', size='xs')
                    adapter_display_container = ui.column().classes('w-full gap-1 mt-2 text-black')  # 显示已保存的网络适配器
                    adapter_container = ui.column().classes('w-full gap-1 text-black')

                    refresh_adapter_display()

                    # only 1 adapter:
                    # with ui.row().classes('items-center gap-1 text-black'):
                    #     if config['architecture'] == 'x86_64':
                    #         ui.label('网络适配器:').classes('text-xs font-bold w-24')
                    #         net_select = ui.select(["virtio", "e1000", "i82559c", "rtl8139", "vmxnet3"], value=config['network_adapter']).props('dense outlined').classes('w-32 text-black')
                    #         net_select.on_value_change(adapter_changed)
                    #     else:
                    #         config['network_adapter'] = 'i82559c'
                    #         ui.label('网络适配器: AArch64架构默认提供i82559c网络适配器.').classes('text-xs font-bold w-full')
                    #         # net_select = ui.select(["e1000e"], value=config['network_adapter']).props('dense outlined').classes('w-32 text-black')

                    # CD/DVD
                    with ui.row():
                        ui.label('CD/DVD:').classes('text-xs font-bold text-black')
                        with ui.label().classes('text-xs font-bold text-blue').on('click', lambda: add_cdrom_entry()):
                            ui.icon('add', color='primary', size='xs')
                    cdrom_display = ui.column().classes('w-full gap-1 mt-2 text-black')  # 显示已保存的网络适配器
                    cdrom_selectr = ui.column().classes('w-full gap-1 text-black')


                    # with ui.row().classes('items-center gap-1 text-black'):
                    #     ui.label('CD/DVD:').classes('text-xs font-bold w-24')
                    #     iso_select = ui.select(
                    #         options={iso['path']: iso['path'] for iso in ISO_LIST},
                    #         value=config['cdrom'] if config['cdrom'] in [iso['path'] for iso in ISO_LIST] else None).props('dense outlined').classes('w-48 text-black')
                    #     iso_select.on_value_change(cdrom_changed)

                    # # 启动模式
                    # with ui.row().classes('items-center gap-1 text-black'):
                    #     ui.label('启动模式:').classes('text-xs font-bold w-24')
                    #     boot_radio = ui.radio(['BIOS', 'UEFI'], value='BIOS' if config['boot_mode'] == 'bios' else 'UEFI').classes('text-xs').props('dense')
                    #     boot_radio.on("change",lambda e: config.update(boot_mode='bios' if e.value == 'BIOS' else 'uefi'))

                def render_step5():
                    ui.label('即将完成').classes('text-sm font-bold text-black')
                    ui.label('确认以下配置：').classes('text-xs text-blue-700')
                    # 显示摘要
                    with ui.column().classes('gap-1 text-xs text-blue-700'):
                        ui.label(f"虚拟机名称: {config['name'] or '未命名'}").classes('text-black')
                        ui.label(f"操作系统: {config['os_family']} {config['os_version']}").classes('text-black')
                        ui.label(f"存储: {config['storage'] or '未选择'}").classes('text-black')
                        ui.label(f"CPU: {config['cpu_sockets']} 槽位 × {config['cpu_cores']} 核心 = {config['cpu_sockets'] * config['cpu_cores']} 线程").classes('text-black')
                        ui.label(f"内存: {config['memory']} {config['memory_unit']}").classes('text-black')
                        ui.label(f"网络适配器: {len(config['networks'])} 个").classes('text-black')
                        for idx, nic in enumerate(config['networks']):
                            ui.label(f"适配器{idx + 1}: {nic['mode']}").classes('text-green')
                        ui.label(f"启动模式: {config['boot_mode'].upper()}").classes('text-black')
                        ui.label(f"磁盘: {len(config['disks'])} 个").classes('text-black')
                        for idx, disk in enumerate(config['disks']):
                            ui.label(f"磁盘{idx + 1}: {disk['mode']} {disk['size']} GB.").classes('text-green')
                        # ui.label(f"CD/DVD: {config['cdrom'] or '无'}")
                        ui.label(f"CD/DVD: {len(config['cdroms'])} 个").classes('text-black')
                        for idx, cdrom in enumerate(config['cdroms']):
                            ui.label(f"ISO:{idx + 1}: {cdrom['mode']} {cdrom['path']}").classes('text-green')

                # ---------- 导航函数 ----------
                def prev_step():
                    nonlocal current_step
                    if current_step > 0:
                        current_step -= 1
                        render_step(current_step)

                def next_step():
                    nonlocal current_step
                    if current_step < 4:
                        # 验证当前步骤的数据
                        if current_step == 0:
                            if len(EXISTING_QEMUS) >= 500:
                                ui.notify(f'虚拟机数量超过500.', type='negative')
                                dialog.close()
                            else:
                                if config['architecture'] == 'aarch64':
                                    config['boot_mode'] = 'UEFI'
                                    ui.notify('AArch64架构强制采用UEFI启动模式', type='positive')
                                elif config['architecture'] == 'x86_64':
                                    ui.notify('选择' + config['boot_mode'] + '启动模式', type='positive')
                        elif current_step == 1:
                            if not config['name']:
                                ui.notify('请输入虚拟机名称', type='warning')
                                return
                            elif config['name'] in EXISTING_QEMUS:
                                ui.notify('虚拟机名称重复', type='warning')
                                return
                            elif not re.fullmatch(r"[a-zA-Z0-9._-]+", config['name']):
                                ui.notify('虚拟机名称含有不合理字符, 合理字符:a-zA-Z0-9._-', type='warning')
                                return
                            elif (config['os_family'] in ['Other', '']) and (config['os_version'] == ''):
                                ui.notify('选择操作系统类型/版本', type='warning')
                                return
                        elif current_step == 2:
                            if not config['storage']:
                                ui.notify('请选择存储单元', type='warning')
                                return
                        elif current_step == 3:
                            if (config['cpu_sockets'] * config['cpu_cores']) > PHYSICAL_CPU_TOTAL:
                                ui.notify(
                                    f'CPU线程数({config["cpu_sockets"]} x {config["cpu_cores"]})大于宿主机总量.',
                                    type='warning')
                                return
                            elif config['memory_unit'] == 'MB':
                                memoryc = config['memory'] / 1024
                                if memoryc >= AVAILABLE_MEMORY_GB:
                                    ui.notify(f'内存数({memoryc}GB)大于剩余可用内存.', type='warning')
                                    return
                            elif config['memory_unit'] == 'GB':
                                if config['memory'] >= AVAILABLE_MEMORY_GB:
                                    ui.notify(f'内存数({config["memory"]}GB)大于剩余可用内存.',
                                              type='warning')
                                    return
                        # 其他步骤可加验证
                        current_step += 1
                        render_step(current_step)

                def finish():
                    # 收集所有配置到最终的参数字典
                    for x in ISO_LIST:
                        if config['cdrom'] == x['path']:
                            config['cdrom_file'] = x['file']
                    params = {
                        'name': config['name'],
                        'boot_mode': config['boot_mode'],
                        'architecture': config['architecture'],
                        'os_family': config['os_family'],
                        'os_version': config['os_version'],
                        'storage': config['storage'],
                        'cpu_sockets': config['cpu_sockets'],
                        'cpu_cores': config['cpu_cores'],
                        'memory': int(config['memory']),
                        'memory_unit': config['memory_unit'],
                        'disks': config['disks'],
                        'networks': config['networks'],
                        'groupport': None,
                        'cdroms': config['cdroms'],
                    }.copy()
                    dialog.close()
                    on_finish(params)

                # ---------- 步骤渲染函数 ----------
                def render_step(step_idx):
                    step_container.clear()
                    with step_container:
                        if step_idx == 0:
                            render_step1()
                        elif step_idx == 1:
                            render_step2()
                        elif step_idx == 2:
                            render_step3()
                        elif step_idx == 3:
                            render_step4()
                        elif step_idx == 4:
                            render_step5()
                    # 更新导航高亮
                    ui.run_javascript(f"""
                    var elements = document.getElementsByClassName("select_setp_class");
                    for (let i = 0; i < elements.length; i++) {{
                        let item = elements[i];
                        if (i === {step_idx}) {{
                            item.classList.remove("text-black");
                            item.classList.add("text-blue");
                        }} else {{
                            item.classList.remove("text-blue");
                            item.classList.add("text-black");
                        }}
                    }}
                    """)

                    # 按钮状态
                    prev_btn.visible = step_idx > 0
                    next_btn.visible = step_idx < 4
                    finish_btn.visible = step_idx == 4

                # 对话框构建
                with ui.dialog().props('maximized') as dialog, ui.card().classes('w-[800px] max-h-[60vh] p-0 m-0 bg-blue-grey-900 text-white') as card:
                    # 主布局：左右结构
                    with ui.row().classes('w-full h-full p-0 m-0'):
                        # 左侧步骤列表 (固定宽度)
                        with ui.column().classes('w-64 bg-blue-grey-800 text-black h-full p-2 gap-0 flex-shrink-0'):
                            for idx, step in enumerate(steps):
                                with ui.row().classes('items-center gap-2 p-1 rounded select_setp_class') as row:
                                    ui.icon(step['icon'], size='sm')
                                    ui.label(step['title']).classes('text-xs')
                                # 保存 row 以便更新高亮
                                step['_row'] = row

                        # 右侧内容区域 (flex-1)
                        with ui.column().classes('flex-1 p-2 gap-2 overflow-auto'):
                            # 步骤容器 (用于显示当前步骤)
                            step_container = ui.column().classes('w-full gap-1')

                            # 底部按钮
                            with ui.row().classes('w-full justify-end gap-2 mt-2'):
                                ui.button('取消', on_click=dialog.close).props('flat').classes('text-blue-300')
                                prev_btn = ui.button('上一页', on_click=prev_step).props('flat').classes('text-blue-300')
                                next_btn = ui.button('下一页', on_click=next_step).props('dense').classes('text-white')
                                finish_btn = ui.button('完成', on_click=finish).props('dense').classes('text-white')
                                finish_btn.visible = False

                # 打开对话框函数
                def open_wizard():
                    nonlocal current_step
                    nonlocal config
                    current_step = 0
                    config = config_mode.copy()
                    render_step(0)
                    dialog.open()

                return open_wizard

            def on_finish(params):
                # ui.notify(f'创建虚拟机参数: {params}', type='positive')
                # 实际创建逻辑
                try:
                    if qemu_utils.create_qemuvm(vmconfig=params):
                        ui.notify(f'✅ 虚拟机 {params["name"]} 创建成功！', type='positive')
                        ui.navigate.to('/vm.qemu')
                    else:
                        ui.notify(f'❌ 创建失败: {params["name"]}', type='negative')
                except Exception as e:
                    pass
                    # ui.notify(f'❌ 创建失败: {str(e)}', type='negative')

            open_wizard = create_vm_wizard(on_finish)
            ui.button("创建虚拟机", icon="add", on_click=open_wizard)
            ui.button("刷新", icon="refresh", on_click=lambda: table_refresh())

        def create_table():
            vm_selected = None
            ui.add_head_html("""
                            <style>
                                .q-table__middle { max-height: 250px; overflow-y: auto; }
                                .q-table thead tr th { position: sticky; top: 0; z-index: 2; background: white; }
                            </style>
                            """)
            columes = qemu_utils.colume()
            vm_data = qemu_utils.find_vms()
            with ui.grid().classes('w-full'):
                menu = ui.context_menu().classes("vm-context-menu").style("position: fixed; z-index:9999;")
                table = ui.table(columns=columes, rows=vm_data, row_key="id", selection="single").classes("w-full")
                table.props("dense sticky-header")

            ui.label("累计 " + str(len(vm_data)) + " 项.").classes("text-sm text-blue font-bold")

            # 阻止表格区域的浏览器默认右键菜单
            ui.run_javascript(
                """document.querySelector('.q-table').addEventListener('contextmenu',function(e){e.preventDefault();});""")

            # 左键点击事件（高亮）
            def on_row_click(e):
                nonlocal vm_selected
                vm_selected = e.args[1]
                selected_id = vm_selected["id"]
                selected_name = vm_selected["name"]

                selected_index = vm_data.index(next(v for v in vm_data if v["id"] == selected_id))
                ui.run_javascript(f"""
                    const rows = document.querySelectorAll('.q-table tbody tr');
                    if (rows.length > {selected_index}) {{
                        const checkbox_div = rows[{selected_index}].querySelector('td:first-child div[role="checkbox"][aria-checked="false"]');
                        const checkbox = rows[{selected_index}].querySelector('td:first-child input[type="checkbox"]');
                        if (checkbox_div && checkbox) {{
                            checkbox.click();
                        }}
                    }}
                """)
                ui.notify(f"选择 pVirt VM {selected_name}.")

            # 右键菜单
            async def on_context_menu(e, lo_menu):
                nonlocal vm_selected
                vm_selected = e.args[1]
                # print(vm_selected)
                selected_id = vm_selected["id"]
                selected_name = vm_selected["name"]

                avm = {'id': selected_id, 'name': selected_name}
                action = ''

                selected_index = vm_data.index(next(v for v in vm_data if v["id"] == selected_id))
                await ui.run_javascript(f"""
                    const rows = document.querySelectorAll('.q-table tbody tr');
                    if (rows.length > {selected_index}) {{
                        const checkbox_div = rows[{selected_index}].querySelector('td:first-child div[role="checkbox"][aria-checked="false"]');
                        const checkbox = rows[{selected_index}].querySelector('td:first-child input[type="checkbox"]');
                        if (checkbox_div && checkbox) {{
                            checkbox.click();
                        }}
                    }}
                """)
                if table.selected:
                    # async def guest_function(function: str, data: dict):
                    #     ui.notify(function + str(data), type='positive')
                    #
                    lo_menu.clear()
                    runjsret = await ui.run_javascript(f'''
                        const menu = document.querySelector('.vm-context-menu');
                        if (menu) {{
                            return true;
                        }} else {{
                            return false;
                        }}
                    ''')
                    if runjsret:
                        if vm_selected['running'] in [False, '✘']:
                            with lo_menu:
                                ui.menu_item("开机", on_click=lambda :vm_action('poweron', avm)).props('dense').classes('compact-menu-item')
                                ui.menu_item("删除", on_click=lambda :vm_action('delete', avm)).props('dense').classes('compact-menu-item')
                            lo_menu.open()
                        elif vm_selected['running'] in [True, '✔']:
                            with lo_menu:
                                ui.menu_item("关机", on_click=lambda :vm_action('poweroff', avm)).props('dense').classes('compact-menu-item')
                                ui.menu_item("强制停止", on_click=lambda :vm_action('destroy', avm)).props('dense').classes('compact-menu-item')
                                ui.menu_item("重启", on_click=lambda :vm_action('reset', avm)).props('dense').classes('compact-menu-item')
                                ui.menu_item("断电", on_click=lambda :vm_action('kill', avm)).props('dense').classes('compact-menu-item')
                                ui.menu_item("控制台", on_click=lambda :vm_action('console', avm)).props('dense').classes('compact-menu-item')
                            lo_menu.open()
                else:
                    lo_menu.clear()

            table.on("rowClick", lambda e: on_row_click(e))
            table.on("row-contextmenu", lambda e : on_context_menu(e, menu))
            table.on_select(lambda : select_refresh(table.selected[0]))

        # ----- 上半区（表格） -----
        def set_selected(selected):
            print(selected)
        # with ui.column().classes("w-full flex-1 overflow-hidden p-1").style("height: 40%") as top_area:
        vm_tainer = ui.column().classes("w-full overflow-auto")


        # ----- 分割线 -----
        ui.separator()
        # ----- 下半区（固定内容） -----
        with ui.column().classes("w-full overflow-auto p-2"):
            ui.label("系统资源").classes("text-sm font-bold")
            info_tainer = ui.column().classes()

        table_refresh()

# @ui.page("/vm/virtbox")
@require_login
def virtbox():
    with ui.row().classes('gap-2 mt-4 flex-wrap'):
        ui.label("pVirt v0.1 版本仅支持 Windows 系统的 Oracle VirtBox 虚拟机调用暂未开发。").props("flat").classes("w-full text-orange")


    # 模拟数据
    # =========================
    def generate_vms():
        vms = []
        for i in range(1, 2):
            running = random.choice([True, False])
            vms.append({
                'id': i,
                'name': f'VM-{i:02d}',
                'status': '运行中' if running else '已停止',
                'running': running,
                'cpu': random.randint(1, 4),
                'memory': f"{random.choice([2, 4, 8, 16])}G",
                'disk': f"{random.choice([50, 100, 200, 500])}G",
                'cpu_percent': random.randint(0, 80),
                'mem_percent': random.randint(0, 90),
                'cpu_usage': f"{random.randint(0, 80)}%",
                'mem_usage': f"{random.randint(0, 90)}%",
            })
        return vms

    vm_data = generate_vms()
    selected_id = None

    # =========================
    # 创建表格（带行点击和右键菜单）
    # =========================
    def create_table():
        menu = ui.menu().classes("vm-context-menu").style("position: fixed; z-index:9999;")
        columns = [
            {"name": "id", "label": "ID", "field": "id", "align": "center"},
            {"name": "name", "label": "名称", "field": "name"},
            {"name": "status", "label": "状态", "field": "status"},
            {"name": "running", "label": "运行", "field": "running", "align": "center"},
            {"name": "cpu", "label": "CPU", "field": "cpu"},
            {"name": "memory", "label": "内存", "field": "memory"},
            {"name": "disk", "label": "磁盘", "field": "disk"},
            {"name": "cpu_usage", "label": "CPU占用", "field": "cpu_usage"},
            {"name": "mem_usage", "label": "内存占用", "field": "mem_usage"},
        ]

        rows = []
        for vm in vm_data:
            rows.append({
                "id": vm["id"],
                "name": vm["name"],
                "status": vm["status"],
                "running": "✔" if vm["running"] else "✘",
                "cpu": vm["cpu"],
                "memory": vm["memory"],
                "disk": vm["disk"],
                "cpu_usage": vm["cpu_usage"],
                "mem_usage": vm["mem_usage"],
                "_raw": vm,
            })

        ui.add_head_html("""
                        <style>
                            .q-table__middle { max-height: 250px; overflow-y: auto; }
                            .q-table thead tr th { position: sticky; top: 0; z-index: 2; background: white; }
                        </style>
                        """)
        table = ui.table(columns=columns, rows=rows, row_key="id", selection="single").classes("w-full")
        table.props("dense sticky-header")
        ui.label("累计 " + str(len(rows)) + " 项.").classes("text-sm text-blue font-bold")
        # ui.separator()

        # 阻止表格区域的浏览器默认右键菜单
        ui.run_javascript("""
                            document.querySelector('.q-table').addEventListener('contextmenu', function(e) {
                                e.preventDefault();
                            });
                        """)

        # 行点击事件（高亮）
        def on_row_click(e):
            global selected_id
            row_data = e.args[1]
            selected_id = row_data["id"]
            selected_name = row_data["name"]
            row_index = rows.index(next(r for r in rows if r["id"] == selected_id))
            ui.run_javascript(f"""
                                const rows = document.querySelectorAll('.q-table tbody tr');
                                if (rows.length > {row_index}) {{
                                    const checkbox_div = rows[{row_index}].querySelector('td:first-child div[role="checkbox"][aria-checked="false"]');
                                    const checkbox = rows[{row_index}].querySelector('td:first-child input[type="checkbox"]');
                                    if (checkbox_div && checkbox) {{
                                        checkbox.click();
                                    }}
                                }}
                            """)

            ui.notify(f"选择 VM {selected_name}.")

        table.on("rowClick", on_row_click)

        # 右键菜单
        def on_context_menu(e, lo_meun):
            global selected_id
            row_data = e.args[1]
            selected_id = row_data["id"]
            vm = row_data["_raw"]
            avm = {'id': vm['id'], "name": vm['name']}
            x = e.args[0]["clientX"]
            y = e.args[0]["clientY"]

            row_index = rows.index(next(r for r in rows if r["id"] == selected_id))

            # "q-checkbox__bg absolute"
            ui.run_javascript(f"""
                                const rows = document.querySelectorAll('.q-table tbody tr');
                                if (rows.length > {row_index}) {{
                                    const checkbox_div = rows[{row_index}].querySelector('td:first-child div[role="checkbox"][aria-checked="false"]');
                                    const checkbox = rows[{row_index}].querySelector('td:first-child input[type="checkbox"]');
                                    if (checkbox_div && checkbox) {{
                                        checkbox.click();
                                    }}
                                }}
                            """)

            async def guest_function(function: str, data: dict):
                ui.notify(function + str(data), type='positive')

            lo_meun.clear()
            lo_meun.style(f"position: fixed; left:{x}px; top:{y}px; z-index:9999;")
            with lo_meun:
                if vm["running"]:
                    ui.menu_item("开机").props('dense').classes('compact-menu-item text-gray-400')
                    ui.menu_item("关机", on_click=lambda: guest_function("poweroff", data=avm)).props(
                        'dense').classes('compact-menu-item')
                    ui.menu_item("强制停止", on_click=lambda: guest_function("reset", data=avm)).props(
                        'dense').classes('compact-menu-item')
                    ui.menu_item("重启", on_click=lambda: guest_function("reboot", data=avm)).props(
                        'dense').classes('compact-menu-item')
                    ui.menu_item("控制台", on_click=lambda: guest_function("view", data=avm)).props(
                        'dense').classes('compact-menu-item')
                    ui.menu_item("删除").props('dense').classes('compact-menu-item text-gray-400')
                else:
                    ui.menu_item("开机", on_click=lambda: guest_function("poweron", data=avm)).props(
                        'dense').classes('compact-menu-item')
                    ui.menu_item("关机").props('dense').classes('compact-menu-item text-gray-400')
                    ui.menu_item("强制停止").props('dense').classes('compact-menu-item text-gray-400')
                    ui.menu_item("重启").props('dense').classes('compact-menu-item text-gray-400')
                    ui.menu_item("控制台").props('dense').classes('compact-menu-item text-gray-400')
                    ui.menu_item("删除", on_click=lambda: guest_function("delete", data=avm)).props(
                        'dense').classes('compact-menu-item')
            lo_meun.open()

        table.on("row-contextmenu", lambda e: on_context_menu(e, menu))

        # 初始高亮恢复
        ui.timer(0.1, lambda: ui.run_javascript(f"""
                            document.querySelectorAll('.q-table tbody tr').forEach(el => {{
                                const cells = el.querySelectorAll('td');
                                if (cells.length > 0 && cells[0].textContent.trim() === '{selected_id}') {{
                                    el.classList.add('selected');
                                }}
                            }});
                        """), once=True)

        return table

    # =========================
    # 主布局
    # =========================
    with ui.column().classes("w-full h-screen p-0 m-0 gap-0"):
        # ----- 上半区（表格） -----
        with ui.column().classes("w-full overflow-auto p-1").style("height: 50%") as top_area:
            # 工具栏
            with ui.row().classes("w-full items-center compact-gap"):
                ui.button("创建虚拟机", icon="add", on_click=lambda: ui.notify("创建虚拟机"))
                ui.button("刷新", icon="refresh", on_click=lambda: ui.notify("已刷新"))
            # 表格
            create_table()
        # ----- 分割线 -----
        # ----- 下半区（固定内容） -----
        with ui.column().classes("w-full flex-1 overflow-auto p-2"):
            ui.label("系统日志 / 节点资源").classes("text-sm font-bold")
            ui.separator()


