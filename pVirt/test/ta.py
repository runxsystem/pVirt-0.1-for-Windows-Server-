from nicegui import ui, app
import random



# ---------- 创建多步骤对话框 ----------
def create_vm_wizard(on_finish):
    """
    返回打开向导的函数
    :param on_finish: 提交回调，接收参数字典
    """
    # ---------- 模拟数据 ----------
    PHYSICAL_CPU_TOTAL = 16
    AVAILABLE_MEMORY_GB = 24
    AVAILABLE_STORAGE_GB = 800
    STORAGE_LIST = [
        {'label': 'datastore1 (SSD)', 'free': 500, 'total': 1000},
        {'label': 'datastore2 (HDD)', 'free': 300, 'total': 800},
    ]
    ISO_LIST = [
        {'label': 'Ubuntu 22.04', 'path': '/iso/ubuntu-22.04.iso'},
        {'label': 'CentOS 9', 'path': '/iso/centos-9.iso'},
        {'label': 'Windows Server 2022', 'path': '/iso/win2022.iso'},
    ]
    EXISTING_DISKS = [
        {'label': 'disk1.qcow2', 'path': '/vm/disks/disk1.qcow2', 'size': 20},
        {'label': 'disk2.raw', 'path': '/vm/disks/disk2.raw', 'size': 50},
    ]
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
        'create_type': '',           # 'typical' or 'custom' /# 'bios' or 'uefi'
        'name': '',
        'os_family': 'Other',
        'os_version': '',
        'storage': None,
        'cpu_sockets': 1,
        'cpu_cores': 2,
        'memory': 4,
        'memory_unit': 'GB',
        'disks': [],                       # list of {'mode': 'virtio', 'size_gb': 10, 'existing': None/path}
        'network': 'e1000e',
        'cdrom': None,                    # ISO path or 'host_device'
        'boot_mode': '',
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

    # 磁盘条目管理
    # disk_entries = []  # list of UI elements

    # ---------- 步骤内容 ----------
    def render_step1():
        ui.label('选择启动模式').classes('text-sm font-bold text-black')
        with ui.row().classes('gap-4'):
            radio = ui.radio(['BIOS', 'UEFI'], value='BIOS').props('dense inline').classes('text-xs text-black')
            # 双向绑定：radio 改变时自动同步到 config
            radio.bind_value_to(config, 'boot_mode')

    def render_step2():
        ui.label('名称和客户机操作系统').classes('text-sm font-bold text-black')
        name_input = ui.input('虚拟机名称', value=config['name']).props('outlined dense').classes('w-full text-black')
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
        version_select = ui.select(os_versions[config["os_family"]], label="OS Version", ).props("dense outlined").classes("w-full text-black")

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
        # 辅助函数
        def update_cpu(s, c):
            config['cpu_sockets'] = int(s or 1)
            config['cpu_cores'] = int(c or 1)
            total_label.set_text(str(config['cpu_sockets'] * config['cpu_cores']))

        # 刷新显示函数
        def refresh_disk_display():
            disk_display_container.clear()
            for disk in config['disks']:
                with disk_display_container:
                    with ui.row().classes('items-center gap-2 bg-grey-200 p-1 rounded w-full text-blue-900'):
                        ui.label(f"序号: {disk['id']}").classes('font-bold text-sm')
                        ui.label(f"模式: {disk['mode']}").classes('font-bold text-sm')
                        ui.label(f"大小: {disk['size']} GB").classes('font-bold text-sm')

                        def delete_disk(d=disk):
                            config['disks'].remove(d)
                            refresh_disk_display()

                        ui.button(icon='delete', on_click=delete_disk).props('dense flat').classes('text-red-400')

        def add_disk_entry(container):
            with container:
                with ui.row().classes('items-center gap-1 bg-blue-grey-800 p-1 rounded w-full text-black') as row:
                    mode = ui.select(['VirtIO', 'SCSI', 'SATA', 'IDE'], value='VirtIO').props('dense outlined').classes('w-32')
                    size = ui.number(value=10, min=1, max=1000, step=1).props('dense outlined').classes('w-16')
                    ui.label('GB').classes('text-xs')

                    def delete_this():
                        row.delete()

                    def click_entry():
                        disks_tmp = config['disks']
                        disks_tmp.append({
                            "id": len(disks_tmp),
                            "new": True,
                            'mode': mode.value,
                            'size': size.value
                        })
                        config.update(disks=disks_tmp.copy())
                        delete_this()
                        refresh_disk_display()

                    ui.button(icon='close', on_click=delete_this).props('dense flat').classes('text-red-400')
                    ui.button(icon='check', on_click=click_entry).props('dense flat').classes('text-green-400')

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

                    existing.on('change', lambda e, checked=existing.value: toggle_existing(checked))

                    # 删除按钮（使用 entry 和 row）
                    def delete_this():
                        # 从 container 中移除行
                        row.delete()  # 或 container.remove(row)


                    del_btn = ui.button(icon='delete', on_click=delete_this).props('dense flat').classes('text-red-400')

        def adapter_changed(e):
            config["network"] = e.value

        def cdrom_changed(e):
            config["cdrom"] = e.value

        ui.label('自定义设置').classes('text-sm font-bold text-black')
        # CPU
        with ui.row().classes('items-center gap-1 text-black'):
            ui.label('CPU:').classes('text-xs font-bold w-16')
            sockets = ui.number(value=config['cpu_sockets'], min=1, step=1).props('dense outlined').classes('w-16 text-black')
            cores = ui.number(value=config['cpu_cores'], min=1, step=1).props('dense outlined').classes('w-16 text-black')
            ui.label('(总数: ').classes('text-xs')
            total_label = ui.label(str(config['cpu_sockets'] * config['cpu_cores'])).classes('text-xs font-bold')
            ui.label(f' / {PHYSICAL_CPU_TOTAL})').classes('text-xs')
            sockets.on("change", lambda e: update_cpu(sockets.value, cores.value))
            cores.on("change", lambda e: update_cpu(sockets.value, cores.value))
        # 内存
        with ui.row().classes('items-center gap-1 text-black'):
            ui.label('内存:').classes('text-xs font-bold w-16')
            mem_val = ui.number(value=config['memory'], min=1, step=1).props('dense outlined').classes('w-16 text-black')
            mem_unit = ui.select(['MB', 'GB'], value=config['memory_unit']).props('dense outlined').classes('w-16 text-black')
            ui.label(f'(可用 {AVAILABLE_MEMORY_GB} GB)').classes('text-xs text-gray-400')
            mem_val.on("change", lambda e: config.update(memory=mem_val.value))
            mem_unit.on("change", lambda e: config.update(memory_unit=e.value))

        # 磁盘区域
        ui.label('磁盘:').classes('text-xs font-bold text-black')
        disk_display_container = ui.column().classes('w-full gap-1 mt-2')  # 显示已保存的磁盘
        disk_container = ui.column().classes('w-full gap-1 text-black')  # 用于添加新磁盘的编辑行

        # 添加磁盘按钮
        add_disk_btn = ui.button('添加硬盘', icon='add', on_click=lambda: add_disk_entry(disk_container)).props('dense outline').classes('text-sm text-black')
        refresh_disk_display()

        # 网络适配器
        with ui.row().classes('items-center gap-1 text-black'):
            ui.label('网络适配器:').classes('text-xs font-bold w-24')
            net_select = ui.select(["virtio", "virtio-pci", "e1000", "e1000e", "rtl8139", "vmxnet3"], value=config['network']).props('dense outlined').classes('w-32 text-black')
            net_select.on_value_change(adapter_changed)

        # CD/DVD
        with ui.row().classes('items-center gap-1 text-black'):
            ui.label('CD/DVD:').classes('text-xs font-bold w-24')
            iso_select = ui.select(
                options={iso['label']: iso['path'] for iso in ISO_LIST},
                value=config['cdrom'] if config['cdrom'] in [iso['path'] for iso in ISO_LIST] else None
            ).props('dense outlined').classes('w-48 text-black')
            iso_select.on_value_change(cdrom_changed)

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
            ui.label(f"虚拟机名称: {config['name'] or '未命名'}")
            ui.label(f"操作系统: {config['os_family']} {config['os_version']}")
            ui.label(f"存储: {config['storage'] or '未选择'}")
            ui.label(f"CPU: {config['cpu_sockets']} 槽位 × {config['cpu_cores']} 核心 = {config['cpu_sockets']*config['cpu_cores']} 线程")
            ui.label(f"内存: {config['memory']} {config['memory_unit']}")
            ui.label(f"网络适配器: {config['network']}")
            ui.label(f"CD/DVD: {config['cdrom'] or '无'}")
            ui.label(f"启动模式: {config['boot_mode'].upper()}")
            ui.label(f"磁盘: {len(config['disks'])} 个")
            for idx, disk in enumerate(config['disks']):
                ui.label(f"磁盘{idx+1}: {disk['mode']} {disk['size']} GB.").classes('text-green')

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
                ui.notify('选择' + config['boot_mode'] +'启动模式', type='positive')
            elif current_step == 1:
                if not config['name']:
                    ui.notify('请输入虚拟机名称', type='warning')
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
                    ui.notify(f'CPU线程数({config["cpu_sockets"]} x {config["cpu_cores"]})大于宿主机总量.', type='warning')
                    return
                elif config['memory_unit'] == 'MB':
                    memoryc = config['memory'] / 1024
                    if memoryc >= AVAILABLE_MEMORY_GB:
                        ui.notify(f'内存数({memoryc}GB)大于剩余可用内存.', type='warning')
                        return
                elif config['memory_unit'] == 'GB':
                    if config['memory'] >= AVAILABLE_MEMORY_GB:
                        ui.notify(f'内存数({config["memory"]}GB)大于剩余可用内存.', type='warning')
                        return
            # 其他步骤可加验证
            current_step += 1
            render_step(current_step)

    def finish():
        # 收集所有配置到最终的参数字典
        params = {
            'create_type': config['create_type'],
            'name': config['name'],
            'os_family': config['os_family'],
            'os_version': config['os_version'],
            'storage': config['storage'],
            'cpu_sockets': config['cpu_sockets'],
            'cpu_cores': config['cpu_cores'],
            'memory': config['memory'],
            'memory_unit': config['memory_unit'],
            'disks': config['disks'],
            'network': config['network'],
            'cdrom': config['cdrom'],
            'boot_mode': config['boot_mode'],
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

# ---------- 使用示例 ----------
@ui.page('/')
def main():
    ui.label('虚拟机管理').classes('text-2xl m-4')

    def on_finish(params):
        ui.notify(f'创建虚拟机参数: {params}', type='positive')
        # 实际创建逻辑

    open_wizard = create_vm_wizard(on_finish)
    ui.button('创建虚拟机', on_click=open_wizard).props('outline')

ui.run(title='ESXi风格向导')