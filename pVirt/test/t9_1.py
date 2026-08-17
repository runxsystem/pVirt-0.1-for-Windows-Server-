# # # z = ["关机","强制停止","重启","控制台", "开机","删除"]
# # # zz = [ "PowerOff","Destroy","Reset","Console", "PowerOn","Delete"]
# # # zzz = ["poweroff","destroy","reset","console","poweron","delete"]
# # # data = {}
# # # for x in range(6):
# # #     data[z[x]] = zzz[x]
# # #     data[zz[x]] = zzz[x]
# # # print(data)
# #
# # import psutil
# # import time
# # #
# # # # 先对所有进程调用一次（获取基准值）
# # # for proc in psutil.process_iter():
# # #     try:
# # #         proc.cpu_percent()
# # #     except:
# # #         pass
# # #
# # # # 等待一段时间
# # # time.sleep(0.1)
# # #
# # # # 再次获取（此时的值为实际使用率）
# # # for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
# # #     try:
# # #         print(proc.info)
# # #     except:
# # #         pass
# #
# # # import psutil
# # #
# # # # 获取指定PID的进程
# # # pid = 1234
# # # try:
# # #     proc = psutil.Process(pid)
# # #
# # #     # 命令行
# # #     cmdline = proc.cmdline()  # 返回列表
# # #     # 或完整字符串
# # #     cmdline_str = ' '.join(proc.cmdline())
# # #
# # #     # CPU使用率
# # #     cpu_percent = proc.cpu_percent(interval=0.1)  # 需要间隔时间
# # #
# # #     # 内存信息
# # #     mem_info = proc.memory_info()
# # #     rss = mem_info.rss  # 物理内存（字节）
# # #     vms = mem_info.vms  # 虚拟内存
# # #     mem_percent = proc.memory_percent()  # 内存占用百分比
# # #
# # #     # 其他常用信息
# # #     name = proc.name()
# # #     status = proc.status()
# # #     create_time = proc.create_time()
# # #     exe = proc.exe()
# # #     cwd = proc.cwd()
# # #     num_threads = proc.num_threads()
# # #
# # #     # 网络连接
# # #     connections = proc.connections()
# # #
# # #     # IO信息
# # #     io_counters = proc.io_counters()
# # #
# # # except psutil.NoSuchProcess:
# # #     print(f"进程 {pid} 不存在")
# # # except psutil.AccessDenied:
# # #     print(f"没有权限访问进程 {pid}")
# # #
# # # # 遍历所有进程
# # # for proc in psutil.process_iter(['pid', 'name', 'cmdline', 'cpu_percent', 'memory_percent']):
# # #     try:
# # #         pinfo = proc.info
# # #         print(f"PID: {pinfo['pid']}, Name: {pinfo['name']}, CPU: {pinfo['cpu_percent']}%")
# # #     except (psutil.NoSuchProcess, psutil.AccessDenied):
# # #         pass
# #
# # import ctypes
# # from ctypes import wintypes
# # import time
# #
# # # Windows API 常量
# # TH32CS_SNAPPROCESS = 0x00000002
# # PROCESS_QUERY_INFORMATION = 0x0400
# # PROCESS_VM_READ = 0x0010
# #
# #
# # class PROCESSENTRY32(ctypes.Structure):
# #     _fields_ = [
# #         ("dwSize", wintypes.DWORD),
# #         ("cntUsage", wintypes.DWORD),
# #         ("th32ProcessID", wintypes.DWORD),
# #         ("th32DefaultHeapID", ctypes.POINTER(wintypes.ULONG)),
# #         ("th32ModuleID", wintypes.DWORD),
# #         ("cntThreads", wintypes.DWORD),
# #         ("th32ParentProcessID", wintypes.DWORD),
# #         ("pcPriClassBase", wintypes.LONG),
# #         ("dwFlags", wintypes.DWORD),
# #         ("szExeFile", wintypes.CHAR * 260)
# #     ]
# #
# #
# # def get_process_info_pid(pid):
# #     """使用Windows API获取单个进程信息"""
# #     kernel32 = ctypes.windll.kernel32
# #
# #     # 打开进程句柄
# #     hProcess = kernel32.OpenProcess(
# #         PROCESS_QUERY_INFORMATION | PROCESS_VM_READ,
# #         False, pid
# #     )
# #
# #     if not hProcess:
# #         return None
# #
# #     info = {'pid': pid}
# #
# #     try:
# #         # 获取进程名称
# #         exe_name = (ctypes.c_char * 260)()
# #         size = wintypes.DWORD(260)
# #         if kernel32.QueryFullProcessImageNameA(hProcess, 0, exe_name, ctypes.byref(size)):
# #             info['exe'] = exe_name.value.decode('gbk', errors='ignore')
# #
# #         # 获取内存信息
# #         class PROCESS_MEMORY_COUNTERS(ctypes.Structure):
# #             _fields_ = [
# #                 ("cb", wintypes.DWORD),
# #                 ("PageFaultCount", wintypes.DWORD),
# #                 ("PeakWorkingSetSize", ctypes.c_size_t),
# #                 ("WorkingSetSize", ctypes.c_size_t),
# #                 ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
# #                 ("QuotaPagedPoolUsage", ctypes.c_size_t),
# #                 ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
# #                 ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
# #                 ("PagefileUsage", ctypes.c_size_t),
# #                 ("PeakPagefileUsage", ctypes.c_size_t)
# #             ]
# #
# #         pmc = PROCESS_MEMORY_COUNTERS()
# #         pmc.cb = ctypes.sizeof(pmc)
# #         if kernel32.GetProcessMemoryInfo(hProcess, ctypes.byref(pmc), pmc.cb):
# #             info['memory_bytes'] = pmc.WorkingSetSize  # 物理内存
# #
# #         # 获取命令行（需要特殊处理）
# #         # Windows 10及以上版本可以使用 NtQueryInformationProcess
# #
# #     finally:
# #         kernel32.CloseHandle(hProcess)
# #
# #     return info
# #
# #
# # # 枚举所有进程
# # def enum_processes_simple():
# #     """快速枚举所有进程（仅名称和PID）"""
# #     kernel32 = ctypes.windll.kernel32
# #
# #     snapshot = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
# #     if snapshot == -1:
# #         return
# #
# #     pe32 = PROCESSENTRY32()
# #     pe32.dwSize = ctypes.sizeof(PROCESSENTRY32)
# #
# #     processes = []
# #     if kernel32.Process32First(snapshot, ctypes.byref(pe32)):
# #         while True:
# #             processes.append({
# #                 'pid': pe32.th32ProcessID,
# #                 'name': pe32.szExeFile.decode('gbk', errors='ignore'),
# #                 'threads': pe32.cntThreads,
# #                 'parent_pid': pe32.th32ParentProcessID
# #             })
# #             if not kernel32.Process32Next(snapshot, ctypes.byref(pe32)):
# #                 break
# #
# #     kernel32.CloseHandle(snapshot)
# #     return processes
# # enum_processes_simple()
#
# import wmi
#
# c = wmi.WMI()
#
# # 获取特定进程
# for proc in c.Win32_Process(Name='qemu-system-x86_64.exe'):
#     print(f"Name: {proc.Name}")
#     print(f"CommandLine: {proc.CommandLine}")
#     print(f"WorkingSetSize: {int(proc.WorkingSetSize) / 1024 / 1024:.2f} MB")
#     # print(f"ThreadCount: {proc.ThreadCount}")
#     print(f"ProcessID: {proc.ProcessID}")
#     # WMI不直接提供CPU使用率，需要计算
#
#
# # 监控CPU使用率需要两次采样
# def get_cpu_usage_wmi(pid):
#     """通过WMI获取CPU使用率（需要两次采样）"""
#     import time
#     c = wmi.WMI()
#
#     # 第一次采样
#     proc1 = c.Win32_PerfRawData_PerfProc_Process(IDProcess=pid)
#     if not proc1:
#         return None
#     p1 = proc1[0]
#     time.sleep(1)
#
#     # 第二次采样
#     proc2 = c.Win32_PerfRawData_PerfProc_Process(IDProcess=pid)
#     if not proc2:
#         return None
#     p2 = proc2[0]
#
#     cpu_usage = (int(p2.PercentProcessorTime) - int(p1.PercentProcessorTime)) / \
#                 (int(p2.Timestamp_Sys100NS) - int(p1.Timestamp_Sys100NS)) * 100
#     return cpu_usage
import psutil

def get_process_info(proc: psutil.Process):
    """返回进程的 PID、命令行、CPU% 和内存使用（MB）"""
    try:
        print(proc.cmdline())
        cmdline = ' '.join(proc.cmdline())  # 命令行
        cpu_percent = proc.cpu_percent(interval=0.1)  # CPU 使用率（需间隔）
        mem_mb = proc.memory_info().rss / (1024 * 1024)  # 物理内存，MB
        print({
            'pid': proc.pid,
            'cmdline': cmdline[:100] + '...' if len(cmdline) > 100 else cmdline,
            'cpu': round(cpu_percent, 1),
            'memory': round(mem_mb, 1)
        })
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        return None

qemu_procs = []
for proc in psutil.process_iter(['pid', 'name']):
    try:
        if 'msedge' in proc.info['name'].lower():
            print(proc.pid)
            print(proc.cmdline())
            print(proc.cpu_percent(interval=0.1))
            print(round(proc.memory_info().rss / (1024 * 1024), 3))
    except (psutil.NoSuchProcess, psutil.AccessDenied):
        continue
print(qemu_procs)

