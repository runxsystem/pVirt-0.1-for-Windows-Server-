from pathlib import Path
import subprocess
import os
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

class Tap():
    def __init__(self):
        self.dir = "tap-tool"
        self.base_dir = Path(__file__).resolve().parent
        self.cmd_dir = self.base_dir / self.dir
        self.cmd_dir_str = str(Path(self.cmd_dir).absolute())
        self.member = ['__cmd.txt', 'OemVista.inf', 'oemvista.PNF', 'tap0901.cat', 'tap0901.sys', 'tapctl.exe', 'ovpn.inc.cer']
        self.exists = self.check()
        # self.tapctl = F"{self.dir}\\tapctl.exe"
        self.tapctl = "tapctl.exe"
        self.driver_inf = F"{self.cmd_dir_str}\\OemVista.inf"
        self.driver_cer = F"{self.cmd_dir_str}\\ovpn.inc.cer"
        self.driver_installed = False
        self.check_driver()

    def check(self):
        for mem in self.member:
            mem_resolve = Path(self.dir + '\\' + mem).resolve()
            if mem_resolve.exists():
                return False
        return True

    def help(self):
        return '''OpenVPN 2.5.1 built on Feb 24 2021
Usage:
tapctl <command> [<command specific options>]
Commands:
create     Create a new TUN/TAP adapter
list       List TUN/TAP adapters
delete     Delete specified network adapter
help       Display this text
Hint: Use "tapctl help <command>" to display help for particular command.'''

    def check_driver(self):
        cmd_enum = ["pnputil", "-e"]
        out, err, code = popen_cmd(command=cmd_enum)
        for line in out.split("\n"):
            text = line.strip()
            if text.startswith("Driver package provider") or text.startswith("驱动程序程序包提供程序:"):
                if text.endswith("TAP-Windows Provider V9"):
                    self.driver_installed = True
                    break

    def add_driver(self):
        # cmd = ["pnputil", "/add-driver", self.driver_inf, "/install"]
        cmd_inst_dri = ["pnputil", "-i", "-a", self.driver_inf]
        cmd_inst_cer = ["certutil", "-addstore", "TrustedPublisher", self.driver_cer]
        out, err, code = popen_cmd(command=cmd_inst_cer)
        # print(out)
        if code == 0:
            out, err, code = popen_cmd(command=cmd_inst_dri)
            # print(out)
            if code == 0:
                self.driver_installed = True
                return True
        return False

    def del_driver(self):
        cmd_enum = ["pnputil", "-e"]
        cmd_deld = ["pnputil", "-d"]
        cmd_dump = ["certutil", "-dump", self.driver_cer]
        cmd_dels = ["certutil", "-delstore", "TrustedPublisher"]
        serial = ""
        published_name = ""
        result = []

        #
        out, err, code = popen_cmd(command=cmd_enum)
        if code == 0:
            temp_name = ""
            for line in out.split("\n"):
                text = line.strip()
                if text.startswith("Driver package provider") or text.startswith("驱动程序程序包提供程序:"):
                    if text.endswith("TAP-Windows Provider V9"):
                        published_name = temp_name
                        break
                if text.startswith("发布名称:") or text.startswith("Published name"):
                    temp_name = text.split()[-1]
        if published_name:
            cmd_deld.append(published_name)
            out, err, code = popen_cmd(command=cmd_deld)
            # print(out)
            if code == 0:
                result.append(True)
            else:
                result.append(False)

        out, err, code = popen_cmd(command=cmd_dump)
        if code == 0:
            for line in out.split("\n"):
                text = line.strip()
                if text.startswith("序列号:") or text.startswith("Serial Number:"):
                    serial = text.split()[-1]
        if serial:
            cmd_dels.append(serial)
            out, err, code = popen_cmd(command=cmd_dels)
            # print(out)
            if code == 0:
                result.append(True)
            else:
                result.append(False)

        if all(result):
            self.driver_installed = False
            return True
        return False

    def add_tapnic(self, name: str) -> dict:
        os.chdir(self.cmd_dir_str)
        # print(name, "tap")
        if re.fullmatch(r'[A-Za-z0-9_-]+', name):
            cmd_tap = [F".\\{self.tapctl}", "create", "--name", name, "--hwid", "root\\tap0901"]
            out, err, code = popen_cmd(command=cmd_tap)
            if code == 0:
                if code == 0:
                    for nstr in out.split("\n"):
                        text = nstr.strip()
                        if re.fullmatch("^[{A-Za-z0-9-}]+$", text):
                            return {"name": name, "guid": text}
            return {}

    def find_tapnic(self) -> list:
        os.chdir(self.cmd_dir_str)
        cmd_tap = [F".\\{self.tapctl}", "list"]
        out, err, code = popen_cmd(command=cmd_tap)
        tapnic = []
        if code == 0:
            for nstr in out.split("\n"):
                text = nstr.strip()
                if re.match("^[{A-Za-z0-9_-}]+.+$", text):
                    text_dict = text.split()
                    tapnic.append({
                        "name": text_dict[-1],
                        "guid": text_dict[0]
                    })
        return tapnic

    def del_tapnic(self, name: str) -> bool:
        os.chdir(self.cmd_dir_str)
        cmd_tap = [F".\\{self.tapctl}", "delete", name]
        out, err, code = popen_cmd(command=cmd_tap)
        if code == 0:
            return True
        return False


