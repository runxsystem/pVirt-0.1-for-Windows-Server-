from bin import store, qemu_utils

# print(store.load().values())
print(qemu_utils.find_qqmu_yaml())
print(qemu_utils.find_qemu_process())
print(qemu_utils.find_vms())
print(store.load())

# pages:
# from pages.api import qemu_action
# from pages.dashboard import dashboard
# from pages.management import management
# from pages.storage import datastore, browser_page
# from pages.network import network, qemuNetwork, virtboxNetwork
# from pages.guest import qemuvm, virtbox
# from pages.novnc import vnc_proxy
# from pages.host import host

# import random
#
# print(round(random.random() * 10, 10))
import uuid
# print(type(uuid.uuid4().__str__()))

import psutil
import socket

def get_listening_ports(min_port=15700):
    """
    获取所有 TCP 监听端口，并过滤出大于等于 min_port 的端口。
    返回: 列表，每个元素为 (端口号, 进程ID, 进程名称)
    """
    result = []
    # psutil.net_connections(kind='inet') 返回所有 IPv4/IPv6 连接
    # kind='inet' 包含 TCP 和 UDP，我们只关心 TCP 监听
    for conn in psutil.net_connections(kind='tcp'):
        # 只选取状态为 LISTEN 的连接
        if conn.status == psutil.CONN_LISTEN:
            # 端口号
            port = conn.laddr.port
            if port >= min_port:
                # 尝试获取进程 ID 和名称
                try:
                    proc = psutil.Process(conn.pid) if conn.pid else None
                    proc_name = proc.name() if proc else None
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    proc_name = None
                result.append((port, conn.pid, proc_name))
    # 按端口号排序
    result.sort(key=lambda x: x[0])
    return result

def test_1():
    ports = get_listening_ports(15700)
    if ports:
        print(f"找到 {len(ports)} 个监听端口 (>=15700):")
        for port, pid, name in ports:
            print(f"端口: {port}, PID: {pid}, 进程: {name}")
    else:
        print("没有找到符合条件的监听端口。")

if __name__ == "__main__":

    # min_port = 15700
    # find_port = min_port
    # listen_ed = []
    result = []
    for conn in psutil.net_connections(kind='tcp'):
        if conn.status == psutil.CONN_LISTEN:
            port = conn.laddr.port
            # print(conn)
            result.append(conn)
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = proc.info['name']
            if not name:
                continue
            if 'qemu-system' not in name.lower():
                continue
            pid = proc.info['pid']
            # print(pid)

            for conn in result:
                if pid == conn.pid:
                    port = conn.laddr.port
                    print(port)

        except (
            psutil.NoSuchProcess,
            psutil.AccessDenied,
            psutil.ZombieProcess,
        ):
            continue

    #         listen_ed.append(port)
    # for n_port in range(min_port, 65535, 1):
    #     if n_port not in listen_ed:
    #         find_port = n_port
    #         break
    # print(find_port)
    # import random
    # def random_mac(prefix="52:54:00"):
    #     suffix = ':'.join(f'{random.randint(0, 255):02x}' for _ in range(3))
    #     # return f"{prefix}:{':'.join(suffix[i:i + 2] for i in range(0, 6, 2))}"
    #     return f'{prefix}:{suffix}'
    # print(random_mac())
    # print(hex(31))
    print(["%s"%n for n in range(1, 8, 1)])
    result = [item for n in range(1, 8, 1) for item in ('xx', str(n))]
    # print([dev for n in range(2, 9, 1) for dev in ('-device', f'pcie-root-port,chassis={n},id=pcie.{n},bus=pcie.0,addr=0x1.0x{n-1}')])