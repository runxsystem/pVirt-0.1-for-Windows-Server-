from nicegui import ui

def create_vm_wizard(on_finish):
    steps = [
        {'title': '1选择创建类型', 'icon': 'create_new_folder'},
        {'title': '2选择名称和客户机操作系统', 'icon': 'computer'},
        {'title': '3选择存储', 'icon': 'storage'},
        {'title': '4自定义设置', 'icon': 'settings'},
        {'title': '5即将完成', 'icon': 'check_circle'},
    ]
    current_step = 0

    config = {
        'create_type': 'custom',
        'name': '',
        'os_family': 'Windows',
        'os_version': 'Windows 10',
        'storage': None,
        'cpu_sockets': 1,
        'cpu_cores': 2,
        'memory': 4,
        'memory_unit': 'GB',
        'disks': [],
        'network': 'VM Network',
        'cdrom': None,
        'boot_mode': 'bios',
    }

    disk_entries = []  # 用于存储磁盘条目UI对象的引用

    with ui.dialog() as dialog, ui.card().classes('w-[900px] max-h-[80vh] p-0 m-0 bg-blue-grey-900 text-white') as card:
        with ui.row().classes('w-full h-full p-0 m-0'):
            with ui.column().classes('w-48 bg-blue-grey-800 h-full p-2 gap-0 flex-shrink-0'):
                for idx, step in enumerate(steps):
                    with ui.row().classes('items-center gap-2 p-1 rounded') as row:
                        ui.icon(step['icon'], size='sm').classes('text-blue-300')
                        ui.label(step['title']).classes('text-xs')
                    step['_row'] = row

            with ui.column().classes('flex-1 p-2 gap-2 overflow-auto'):
                step_container = ui.column().classes('w-full gap-1')
                with ui.row().classes('w-full justify-end gap-2 mt-2'):
                    ui.button('取消', on_click=dialog.close).props('flat').classes('text-blue-300')
                    prev_btn = ui.button('上一页', on_click=prev_step).props('flat').classes('text-blue-300')
                    next_btn = ui.button('下一页', on_click=next_step).props('dense').classes('bg-blue-600 text-white')
                    finish_btn = ui.button('完成', on_click=finish).props('dense').classes('bg-green-600 text-white').visible(False)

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
        for idx, step in enumerate(steps):
            if idx == step_idx:
                step['_row'].classes('bg-blue-700')
            else:
                step['_row'].classes('')
        prev_btn.visible = step_idx > 0
        next_btn.visible = step_idx < 4
        finish_btn.visible = step_idx == 4

    # ---------- 步骤函数 ----------
    def render_step1():
        ui.label('选择创建类型').classes('text-sm font-bold')
        with ui.row().classes('gap-4'):
            create_type = ui.radio(['典型', '自定义'], value='自定义', horizontal=True).props('dense').classes('text-xs')
            create_type.on('change', lambda e: config.update(create_type=e.value))

    def render_step2():
        ui.label('名称和客户机操作系统').classes('text-sm font-bold')
        name_input = ui.input('虚拟机名称', value=config['name']).props('outlined dense').classes('w-full text-black')
        name_input.on('change', lambda: config.update(name=name_input.value))
        with ui.row().classes('gap-2'):
            ui.label('客户机操作系统:').classes('text-xs')
            family_select = ui.select(['Windows', 'Linux', 'Other'], value=config['os_family']).props('dense outlined').classes('w-32 text-black')
            version_select = ui.select(['Windows 10', 'Windows Server 2019', 'Ubuntu 20.04', 'CentOS 8'], value=config['os_version']).props('dense outlined').classes('w-40 text-black')
            family_select.on('change', lambda e: config.update(os_family=e.value))
            version_select.on('change', lambda e: config.update(os_version=e.value))

    def render_step3():
        ui.label('选择存储').classes('text-sm font-bold')
        storage_radio = ui.radio(
            options={s['label']: s for s in STORAGE_LIST},
            value=config['storage'] or STORAGE_LIST[0]['label']
        ).classes('text-xs')
        storage_radio.on('change', lambda e: config.update(storage=e.value))
        with ui.row().classes('text-xs text-gray-400'):
            ui.label('容量: ').classes('font-bold')
            ui.label(lambda: f"{STORAGE_LIST[0]['total']} GB (剩余 {STORAGE_LIST[0]['free']} GB)")

    def render_step4():
        ui.label('自定义设置').classes('text-sm font-bold')
        # CPU
        with ui.row().classes('items-center gap-1'):
            ui.label('CPU:').classes('text-xs font-bold w-16')
            sockets = ui.number(value=config['cpu_sockets'], min=1, max=8, step=1).props('dense outlined').classes('w-16 text-black')
            cores = ui.number(value=config['cpu_cores'], min=1, max=8, step=1).props('dense outlined').classes('w-16 text-black')
            ui.label('(总数: ').classes('text-xs')
            total_label = ui.label(str(config['cpu_sockets'] * config['cpu_cores'])).classes('text-xs font-bold')
            ui.label(f' / {PHYSICAL_CPU_TOTAL})').classes('text-xs')
            sockets.on('change', lambda e: update_cpu(sockets.value, cores.value))
            cores.on('change', lambda e: update_cpu(sockets.value, cores.value))
        # 内存
        with ui.row().classes('items-center gap-1'):
            ui.label('内存:').classes('text-xs font-bold w-16')
            mem_val = ui.number(value=config['memory'], min=1, max=64, step=1).props('dense outlined').classes('w-16 text-black')
            mem_unit = ui.select(['MB', 'GB'], value=config['memory_unit']).props('dense outlined').classes('w-16 text-black')
            ui.label(f'(可用 {AVAILABLE_MEMORY_GB} GB)').classes('text-xs text-gray-400')
            mem_val.on('change', lambda e: config.update(memory=mem_val.value))
            mem_unit.on('change', lambda e: config.update(memory_unit=e.value))
        # 磁盘
        ui.label('磁盘:').classes('text-xs font-bold')
        disk_container = ui.column().classes('w-full gap-1')
        add_disk_btn = ui.button('添加硬盘', icon='add', on_click=lambda: add_disk_entry(disk_container)).props('dense outline').classes('text-xs')

        # 网络适配器
        with ui.row().classes('items-center gap-1'):
            ui.label('网络适配器:').classes('text-xs font-bold w-24')
            net_select = ui.select(NETWORKS, value=config['network']).props('dense outlined').classes('w-32 text-black')
            net_select.on('change', lambda e: config.update(network=e.value))
        # CD/DVD
        with ui.row().classes('items-center gap-1'):
            ui.label('CD/DVD:').classes('text-xs font-bold w-24')
            iso_select = ui.select(
                options={iso['label']: iso['path'] for iso in ISO_LIST},
                value=config['cdrom'] if config['cdrom'] in [iso['path'] for iso in ISO_LIST] else None
            ).props('dense outlined').classes('w-48 text-black')
            iso_select.on('change', lambda e: config.update(cdrom=e.value))
            ui.label('或').classes('text-xs')
            host_cb = ui.checkbox('主机设备', value=config['cdrom'] == 'host_device').classes('text-xs')
            host_cb.on('change', lambda e: config.update(cdrom='host_device' if e.value else None))
        # 启动模式
        with ui.row().classes('items-center gap-1'):
            ui.label('启动模式:').classes('text-xs font-bold w-24')
            boot_radio = ui.radio(['BIOS', 'UEFI'], value='BIOS' if config['boot_mode'] == 'bios' else 'UEFI', horizontal=True).classes('text-xs').props('dense')
            boot_radio.on('change', lambda e: config.update(boot_mode='bios' if e.value == 'BIOS' else 'uefi'))

        def update_cpu(s, c):
            config['cpu_sockets'] = int(s or 1)
            config['cpu_cores'] = int(c or 1)
            total_label.set_text(str(config['cpu_sockets'] * config['cpu_cores']))

        def add_disk_entry(container):
            with container:
                with ui.row().classes('items-center gap-1 bg-blue-grey-800 p-1 rounded w-full') as row:
                    mode = ui.select(['virtio', 'virtscsi', 'ide'], value='virtio').props('dense outlined').classes('w-20 text-black')
                    size = ui.number(value=10, min=1, max=1000, step=1).props('dense outlined').classes('w-16 text-black')
                    ui.label('GB').classes('text-xs')
                    existing = ui.checkbox('现有磁盘').classes('text-xs')
                    existing_select = ui.select(
                        options={d['label']: d['path'] for d in EXISTING_DISKS},
                        value=None
                    ).props('dense outlined').classes('w-32 text-black').visible(False)
                    # 存储条目
                    entry = {'mode': mode, 'size': size, 'existing': existing, 'existing_select': existing_select, 'row': row}
                    disk_entries.append(entry)
                    # 切换现有磁盘显示
                    def toggle_existing(checked):
                        existing_select.visible = checked
                        if checked and existing_select.value:
                            for d in EXISTING_DISKS:
                                if d['path'] == existing_select.value:
                                    size.value = d['size_gb']
                                    break
                    existing.on('change', lambda e: toggle_existing(e.value))
                    # 删除
                    def remove():
                        container.remove(row)
                        # 从 disk_entries 中移除该条目
                        for i, ent in enumerate(disk_entries):
                            if ent['row'] == row:
                                disk_entries.pop(i)
                                break
                    ui.button(icon='delete', on_click=remove).props('dense flat').classes('text-red-400')

        # 初始化已有的磁盘条目（如果有）
        if config['disks']:
            for disk in config['disks']:
                add_disk_entry(disk_container)
                # 可根据需要设置默认值

    def render_step5():
        ui.label('即将完成').classes('text-sm font-bold')
        ui.label('确认以下配置：').classes('text-xs')
        with ui.column().classes('gap-1 text-xs'):
            ui.label(f"虚拟机名称: {config['name'] or '未命名'}")
            ui.label(f"操作系统: {config['os_family']} {config['os_version']}")
            ui.label(f"存储: {config['storage'] or '未选择'}")
            ui.label(f"CPU: {config['cpu_sockets']} 槽位 × {config['cpu_cores']} 核心 = {config['cpu_sockets']*config['cpu_cores']} 线程")
            ui.label(f"内存: {config['memory']} {config['memory_unit']}")
            ui.label(f"网络适配器: {config['network']}")
            ui.label(f"CD/DVD: {config['cdrom'] or '无'}")
            ui.label(f"启动模式: {config['boot_mode'].upper()}")
            # 磁盘摘要（实际需从 config['disks'] 读取，但这里未同步，可略过或从 disk_entries 构建）

    def prev_step():
        nonlocal current_step
        if current_step > 0:
            current_step -= 1
            render_step(current_step)

    def next_step():
        nonlocal current_step
        if current_step < 4:
            if current_step == 1:
                if not config['name']:
                    ui.notify('请输入虚拟机名称', type='warning')
                    return
            elif current_step == 2:
                if not config['storage']:
                    ui.notify('请选择存储', type='warning')
                    return
            current_step += 1
            render_step(current_step)

    def finish():
        # 收集磁盘配置（从 disk_entries）
        disks_config = []
        for entry in disk_entries:
            mode = entry['mode'].value
            size = int(entry['size'].value or 0)
            existing_path = entry['existing_select'].value if entry['existing'].value else None
            disks_config.append({'mode': mode, 'size_gb': size, 'existing': existing_path})
        config['disks'] = disks_config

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
        }
        dialog.close()
        on_finish(params)

    def open_wizard():
        nonlocal current_step
        current_step = 0
        render_step(0)
        dialog.open()

    return open_wizard