from bin import store, pVirt_emu
import yaml
from pathlib import Path
import re
# import wmi
import psutil

qemu_names = ['qemu-system-x86_64.exe',  'qemu-system-x86_64w.exe', 'qemu-system-aarch64.exe', 'qemu-system-aarch64w.exe']

'''                <th>名称</th><th>架构</th><th>状态</th><th>运行</th>
                <th>CPU</th><th>内存</th><th>磁盘</th>
                <th>CPU占用</th><th>内存占用</th>'''

def colume():
    return [
        {'name': 'name', 'label': '名称', 'field': 'name', 'align': 'left'},
        {'name': 'architecture', 'label': '架构', 'field': 'architecture', 'align': 'right'},
        {'name': 'status', 'label': '状态', 'field': 'status', 'align': 'right'},
        {'name': 'running', 'label': '运行', 'field': 'running', 'align': 'right'},
        {'name': 'cpu', 'label': 'CPU', 'field': 'cpu', 'align': 'left'},
        {'name': 'memory', 'label': '内存', 'field': 'memory', 'align': 'left'},
        {'name': 'disk', 'label': '磁盘', 'field': 'disk', 'align': 'left'},
        {'name': 'cpu_usage', 'label': 'CPU占用', 'field': 'cpu_usage', 'align': 'left'},
        {'name': 'mem_usage', 'label': '内存占用', 'field': 'mem_usage', 'align': 'left'},
    ]

def create_qemuvm(vmconfig: dict) -> bool:
    # print(vmconfig)
    try:
        vm_datastore = vmconfig['storage']
        vm_name = vmconfig['name']
        vm_storage = Path(store.load()[vm_datastore]['path']) / vm_name
        vm_yaml = vm_storage / f'{vm_name}.yaml'
        vm_storage.mkdir(exist_ok=True)
        if vm_yaml.exists():
            return False
        with open(vm_yaml, 'w', encoding='utf8') as y_obj:
            y_obj.write(yaml.safe_dump(data={"qemu": vmconfig}))
            y_obj.flush()
    except:
        return False
    q = pVirt_emu.pVirt()
    return q.make_disk(define_yaml=vm_yaml)

def find_qemu_process():
    result = []
    # listens = []
    # for conn in psutil.net_connections(kind='tcp'):
    #     if conn.status == psutil.CONN_LISTEN:
    #         listens.append(conn)
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = proc.info['name']
            pid = proc.info['pid']
            if not name:
                continue
            if 'qemu-system' not in name.lower():
                continue
            # -------------------------------
            # QEMU Command Line String
            # -------------------------------
            cmdline = proc.info['cmdline']
            if not cmdline:
                continue
            cmd = ' '.join(cmdline)
            # -------------------------------
            # QEMU Name
            # -------------------------------
            vm_name = None
            match = re.search(r'(?:^|\s)-name\s+(\S+)', cmd)
            if match:
                vm_name = match.group(1)
            # -------------------------------
            # QEMU 内存
            # -------------------------------
            memory = None
            match = re.search(r'(?:^|\s)-m\s+(\S+)', cmd)
            if match:
                memory = match.group(1)
            # -------------------------------
            # VNC websocket
            # -------------------------------
            # print(pid)
            # q_listen = []
            # for conn in listens:
            #     if pid == conn.pid:
            #         port = conn.laddr.port
            #         q_listen.append(port)
            vnc_port = None
            match = re.search(r'\s-vnc\s(?:[^,\s:]+)?(:\d+)(?![^\s]?,to=\d+,)', cmd)
            if match:
                vnc_port = match.group(1)
            websocket_port = None
            match = re.search(r'websocket=(?:[^,\s:]+:)?(\d+)', cmd)
            if match:
                websocket_port = int(match.group(1))
            qmp_port = None
            match = re.search(r'\s-qmp\s+tcp:(?:[^,\s:]+:)?(\d+),server=on,wait=off', cmd)
            if match:
                qmp_port = int(match.group(1))
            monitor_port = None
            match = re.search(r'\s-monitor\s+tcp:(?:[^,\s:]+:)?(\d+),server=on,wait=off', cmd)
            if match:
                monitor_port = int(match.group(1))
                mon = pVirt_emu.Monitor(port=int(monitor_port))
                match2 = re.search(r'Server:\s+(?:[^:\s]+:)?(\d+)\s+\(ipv4\)', mon.netcat('info vnc'))
                if match2 and (not vnc_port):
                    vnc_port = int(match2.group(1))
            # -------------------------------
            # 进程内存
            # -------------------------------
            mem = proc.memory_info()
            result.append({
                'name': vm_name,
                'pid': proc.pid,
                'cmdline': cmdline,
                'qemu_memory': memory,
                'vnc_port': vnc_port,
                'vnc_websocket_port': websocket_port,
                'qmp_port': qmp_port,
                'monitor_port': monitor_port,
                # 'tcp_listen': q_listen,
                'memory_rss': round(mem.rss / 1024 / 1024, 3),
                'memory_percent': round(proc.memory_percent(), 3)
            })
        except (
                psutil.NoSuchProcess,
                psutil.AccessDenied,
                psutil.ZombieProcess,
        ):
            continue
    return result

def qemu_process(vm_name) -> dict:
    for avm in find_qemu_process():
        if vm_name in avm['cmdline']:
            return avm
    return {}

def find_qqmu_yaml():
    qemu_yamls = []
    for path in [_['path'] for _ in store.load().values()]:
        for member in list(Path(path).rglob("*/*yaml")):
            qemu_yamls.append(member.absolute().__str__())
    return qemu_yamls

def find_qemu_names():
    names = []
    vm_list = find_qqmu_yaml()
    for vm_yaml in vm_list:
        vm_tmp = vm_yaml.split('\\')
        if (vm_tmp[-2] + '.yaml') == vm_tmp[-1]:
            names.append(vm_tmp[-2])
    return names

def find_qemu_defineyaml():
    vms = {}
    vm_list = find_qqmu_yaml()
    for vm_yaml in vm_list:
        vm_tmp = vm_yaml.split('\\')
        if (vm_tmp[-2] + '.yaml') == vm_tmp[-1]:
            vms[vm_tmp[-2]] = vm_yaml
    return vms

def find_vms():
    process = find_qemu_process()
    vms = []
    vm_pid = 10000
    vm_list = find_qqmu_yaml()
    for vm_yaml in vm_list:
        # print(vm_yaml)
        try:
            with open(vm_yaml, "r", encoding="utf8") as y_bj:
                vm_coinfig = yaml.safe_load(y_bj.read())['qemu']
                # print(vm_coinfig)
                vm_name = vm_coinfig['name']
                vm_arch = vm_coinfig['architecture']
                vm_mem_usage = 0
                vm_mem_percent = 0
                vm_running = False
                vm_status = '已停止'
                for proc in process:
                    if vm_name in proc['cmdline']:
                        vm_pid = proc['pid']
                        vm_mem_usage = proc['memory_rss']
                        vm_mem_percent = proc['memory_percent']
                        vm_running = True
                        vm_status = '运行中'
                        break
                vm_pid += 1
                vm_disk = 0
                for d in vm_coinfig['disks']:
                    vm_disk += d['size']
                vms.append(
                    {
                        "id": vm_pid,
                        'name': vm_name,
                        'architecture': vm_arch,
                        'running': "✔" if vm_running else "✘",
                        'status': vm_status,
                        'cpu': vm_coinfig['cpu_sockets'] * vm_coinfig['cpu_cores'],
                        'memory': f"{vm_coinfig['memory']} {vm_coinfig['memory_unit']}",
                        'disk': vm_disk,
                        'cpu_usage': f'{vm_mem_percent} %',
                        'mem_usage': f'{vm_mem_usage} MB',
                        'define': vm_coinfig,
                    }
                )
        except:
            continue
    return vms

def find_vminfos(vm_name):
    try:
        yamlfile = find_qemu_defineyaml()[vm_name]
        with open(file=yamlfile, mode='r', encoding='utf8') as y_obj:
            info = yaml.safe_load(y_obj.read())
            return info['qemu']
    except:
        return {}
