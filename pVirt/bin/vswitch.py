from bin.tap import Tap
import subprocess
import wmi
import re

def popen_cmd(command: list, timeout: int = 30) -> tuple[str, str, int]:
    proc = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    # # 逐行读取 stdout（实时输出）
    # while True:
    #     line = proc.stdout.readline()
    #     if not line:
    #         break
    #     print('>>', line.strip())
    #
    # # 等待进程结束并获取剩余输出
    stdout, stderr = proc.communicate(timeout=timeout)
    return stdout, stderr, proc.returncode

class VSwitch():
    def __init__(self):
        self.c = wmi.WMI()
        self.temptap = "TempTap-1990"
        self.name_header = "pVirt_"
        pass

    def find_vswitch(self):
        pass

    def find_physical_ethernet(self):
        for nic in self.c.Win32_NetworkAdapter():
            if nic.PhysicalAdapter:
                print(
                    nic.Name,
                    nic.NetConnectionID
                )

    def create_vswitch(self, bridge, ethernet):
        pass

    def delete_vswitch(self, bridge):
        pass

    def bind_tapnic(self, bridge, tapnic):
        pass

    def unbind_tapnic(self, bridge, tapnic):
        pass

# br = VSwitch()
# print(br.find_physical_ethernet())
#
# from bin.tap import Tap
# t = Tap()
# print(t.find_tapnic())
# print(t.del_tapnic("TempTapAdapter-1990"))
# print(t.del_driver())
# print(t.driver_installed)



