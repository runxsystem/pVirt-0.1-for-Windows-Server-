from bin import store, qemu_utils

menu_data = [
    {
        'label': '数据中心',
        'icon': 'home',
        'children': [
            {
                'label': '节点',
                'icon': 'dns',
                # 'path': '/nodes',
                'children': [
                    {'label': 'local (pve001)', 'icon': 'folder', 'path': '/storage/local'},
                    {'label': 'local-lvm (pve001)', 'icon': 'folder', 'path': '/storage/local-lvm'},
                ]
            },
            {
                'label': '虚拟机',
                'icon': 'computer',
                # 'path': '/vms',
                'children': [
                    {'label': 'local (pve001)', 'icon': 'folder', 'path': '/storage/local'},
                    {'label': 'local-lvm (pve001)', 'icon': 'folder', 'path': '/storage/local-lvm'},
                ]
            },
            {
                'label': 'SDN',
                'icon': 'wifi',
                # 'path': '/sdn',
                'children': [
                    {'label': 'local (pve001)', 'icon': 'folder', 'path': '/storage/local'},
                    {'label': 'local-lvm (pve001)', 'icon': 'folder', 'path': '/storage/local-lvm'},
                ]
            },
            {
                'label': '存储',
                'icon': 'storage',
                # 'path': '/store',
                'children': [
                    {'label': 'local (pve001)', 'icon': 'folder', 'path': '/storage/local'},
                    {'label': 'local-lvm (pve001)', 'icon': 'folder', 'path': '/storage/local-lvm'},
                ]
            }
        ]
    }
]

def finder():
    home = {'label': 'dashboard', 'icon': 'home', 'path': '/'}
    host = {'label': '节点', 'icon': 'dns', 'path': '/host', 'children': [
        {'label': 'dashboard', 'icon': 'home', 'path': '/dashboard'},
        {'label': 'management', 'icon': 'settings', 'path': '/management'}
    ]}
    guest = {'label': '虚拟机', 'icon': 'computer', 'path': '/vm', 'children': []}
    storage = {'label': '存储', 'icon': 'storage', 'path': '/storage', 'children': []}
    sdn = {'label': 'SDN', 'icon': 'language', 'path': '/network', 'children': [
        {'label': 'qemu/nat', 'icon': 'wifi', 'path': '/network/qemu'},
        {'label': 'virtbox/flat', 'icon': 'wifi', 'path': '/network/virtbox'}
    ]}
    # ...
    for child in []:
        host['children'].append({
            'label': child['name'], 'icon': 'setting', 'path': child['path']
        }.copy())
    for child in qemu_utils.find_qemu_names():
        guest['children'].append({
            'label': child, 'icon': 'computer', 'path': f'/vm/qemu/{child}'
        }.copy())
    for child in store.load().values():
        storage['children'].append({
            'label': child['name'], 'icon': 'storage', 'path': f'/storage/datastore/{child["name"]}/browser'
        }.copy())
    for child in []:
        sdn['children'].append({
            'label': child['name'], 'icon': 'wifi', 'path': child['path']
        }.copy())

    return {
        'label': '数据中心',
        'icon': 'home',
        'path': '/',
        'children': [host, guest, storage, sdn]
    }

# print(finder())
