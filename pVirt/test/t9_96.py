import re
import psutil

def get_qemu_info():
    result = []
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            name = proc.info['name']
            if not name:
                continue
            if 'qemu-system' not in name.lower():
                continue
            cmdline = proc.info['cmdline']
            if not cmdline:
                continue
            cmd = ' '.join(cmdline)
            # -------------------------------
            # QEMU 内存
            # -------------------------------
            memory = None
            match = re.search(r'(?:^|\s)-m\s+(\S+)',cmd)
            if match:
                memory = match.group(1)
            # -------------------------------
            # VNC websocket
            # -------------------------------
            websocket_port = None

            match = re.search(r'websocket=(?:[^,\s:]+:)?(\d+)', cmd)

            if match:
                websocket_port = int(match.group(1))
            # -------------------------------
            # 进程内存
            # -------------------------------
            mem = proc.memory_info()
            result.append({
                'pid': proc.pid,
                'cmdline': cmdline,
                'qemu_memory': memory,
                'vnc_websocket_port': websocket_port,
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

print(get_qemu_info())