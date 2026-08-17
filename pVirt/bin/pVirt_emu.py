from pathlib import Path
import subprocess
import os
import yaml
import uuid
import psutil
import shutil
import random
import re
import socket
import json
import time

env_lo = os.environ.copy()
qemu_object = Path(__file__)
if qemu_object.name == 'pVirt_emu.py':
    qemu_home = qemu_object.resolve().parent / 'qemu'
else:
    qemu_home = None

env_lo['PATH'] = r'C:\WINDOWS\system32;C:\WINDOWS;' + qemu_home.absolute().__str__()

def popen_cmd(command: list, **kwargs) -> tuple[str, str, int]:
    proc = subprocess.Popen(
        command,
        env=env_lo,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
        shell=True,
        text=True,
        **kwargs
    )
    stdout = []
    stderr = []
    # for out in proc.stdout.readlines():
    #     stdout.append(out.strip())
    # for err in proc.stderr.readlines():
    #     stderr.append(err.strip())
    # return '\n'.join(stdout), '\n'.join(stderr), proc.returncode
    return ('', '', 0)

class Monitor:
    def __init__(self, host='127.0.0.1', port=6001):
        self.host = host
        self.port = port
        self.addr = (host, port)
        self.sock = None
        self.connected = False
        self.header = ''

    def connect(self):
        if self.connected:
            return True
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(0.5)
            self.sock.connect(self.addr)
            self.connected = True
            self.header = self.receive()
            return True
        except Exception as e:
            print('connect error:', e)
            self.connected = False
            return False

    def receive(self):
        if not self.connected:
            return ''
        result = ''
        while True:
            try:
                data = self.sock.recv(65535)
                if data == b'':
                    self.connected = False
                    break
                result += data.decode(errors='replace')
                # print(data)
            except socket.timeout:
                break
            except Exception as e:
                print('recv error:', e)
                self.connected = False
                break
        return result

    def execute(self, command):
        if not self.connected:
            return ''
        try:
            self.sock.sendall((command.strip() + '\r\n').encode())
            return self.receive()
        except Exception as e:
            print('execute error:', e)
            self.connected = False
            return ''

    def close(self):
        if self.sock:
            try:
                self.sock.shutdown(socket.SHUT_RDWR)
            except:
                pass
            try:
                self.sock.close()
            except:
                pass
        self.sock = None
        self.connected = False

    def netcat(self, cmd):
        try:
            if not self.connect():
                return ''
            return self.execute(cmd)
        finally:
            self.close()

class pVirt():
    def __init__(self):
        self.qemu_home = qemu_home
        self.qemu_x86_64 = 'qemu-system-x86_64'
        self.qemu_aarch64 = 'qemu-system-aarch64'
        self.qemu_img = 'qemu-img'
        # self.qemu_x86_64w = 'qemu-system-x86_64w'
        # self.qemu_aarch64w = 'qemu-system-aarch64w'

        # self.qemu_aarch64_firmware = self.qemu_home / 'Uefi/QEMU_EFI.fd'
        self.qemu_amd64_ovmf_code = self.qemu_home / 'Uefi/OVMF_CODE.fd'
        self.qemu_amd64_ovmf_vars = self.qemu_home / 'Uefi/OVMF_VARS.fd'
        self.qemu_aarch64_ovmf_code = self.qemu_home / 'Uefi/edk2-aarch64-code.fd'
        self.qemu_aarch64_ovmf_vars = self.qemu_home / 'Uefi/edk2-arm-vars.fd'

        self.base_define = [
            'name',
            'architecture',
            'boot_mode',
            'cpu_cores',
            'cpu_sockets',
            'memory',
            'memory_unit',
            'disks',
            'cdroms',
            'networks',
            'os_family'
        ]

        self.pvirt_vm_home = None
        self.self_machine = 'pc' # pc or q35
        self.pci = 'pci'
        self.PCIn = 'pci.0'
        self.pvirtcfg = 'pVirt-Emulated.cfg'

    def help(self, arch='x86_64'):
        if arch == 'aarch64':
            cmd = self.qemu_aarch64
        else:
            cmd = self.qemu_x86_64
        out, err, code = popen_cmd([cmd, '-h'])
        if code == 0:
            return out
        return err

    def device_args2cfg(self, pcieset: list) -> list:
        pretext = []
        for ind in range(len(pcieset) // 2):
            pretext_sub = []
            device = pcieset[2 * ind]
            if device in ['-device', '-netdev', '-drive']:
                dev_name = device.replace('-', '')
            else:
                continue
            infos = pcieset[2 * ind + 1]
            match = re.search(r',id=([^,]+)', infos)
            if match:
                devid = match.group(1)
                pretext_sub.append(f'[{dev_name} "{devid}"]')
                for xargs in infos.split(','):
                    if xargs.count('=') == 0:
                        pretext_sub.insert(1, f'  driver = "{xargs}"')
                    elif re.match('^(?!id=).+=', xargs):
                        pretext_sub.append(re.sub(r'^([^=]+)=(.+)$', r'  \1 = "\2"', xargs))
                pretext_sub.append('')
            [pretext.append(x) for x in pretext_sub]

        with open(self.pvirtcfg, 'a+') as cfg_obj:
            cfg_obj.write("\n".join(pretext))
        return pretext

    def define_function(self, define_yaml: str) -> dict:
        yml_path = Path(define_yaml)
        if yml_path.exists():
            vm_path = yml_path.resolve().parent
            vm_yaml = yml_path.resolve().name
            curt_path = os.getcwd()
        else:
            return {}
        self.pvirt_vm_home = vm_path.__str__()
        os.chdir(vm_path.__str__())

        try:
            with open(vm_yaml.__str__(), 'r', encoding='utf8') as f_obj:
                vmconfig = yaml.safe_load(f_obj.read())['qemu']
            vm_name = vmconfig['name']
            this_define = vmconfig.keys()
            for bdname in self.base_define:
                if bdname not in this_define:
                    print(bdname)
                    return {}
        except:
            return {}
        if vmconfig['architecture'] in ['aarch64', 'AArch64']:
            self.PCIn = 'pcie.0'
        if 'uuid' not in vmconfig.keys():
            vmconfig['uuid'] = uuid.uuid4().__str__()
        if 'vncpass' not in vmconfig.keys():
            vmconfig['vncpass'] = str(round(random.random() * 10, 9))

        if 'inner' not in vmconfig.keys():
            vmconfig['inner'] = True
            # print(vmconfig)
            with open(vm_yaml.__str__(), 'w', encoding='utf8') as f_obj:
                f_obj.write(yaml.safe_dump(data={'qemu': vmconfig}))
                f_obj.flush()

        open(file=self.pvirtcfg, mode='w').close()

        os.chdir(curt_path)
        return vmconfig

    def make_disk(self, define_yaml: str):
        yml_path = Path(define_yaml)
        if yml_path.exists():
            vm_path = yml_path.resolve().parent
            vm_yaml = yml_path.resolve().name
            curt_path = os.getcwd()
            os.chdir(vm_path.__str__())
            try:
                with open(vm_yaml.__str__(), 'r', encoding='utf8') as f_obj:
                    vm_config = yaml.safe_load(f_obj.read())['qemu']
            except:
                return False
            # print(vm_config)
            disks_update = []
            create_ed = 0
            if not vm_config['disks']:
                return True
            for disk in vm_config['disks']:
                disk_new = False
                disk_id = disk['id']
                disk_size = disk['size']
                if 'new' in disk.keys():
                    disk_new = disk['new']
                    disk_name = F'{vm_config["name"]}.disk-{disk_id}.qcow2'
                elif 'name' in disk.keys():
                    disk_name = disk['name']
                else:
                    continue
                if os.path.exists(disk_name):
                    continue
                if disk_new:
                    command = [self.qemu_img, 'create', '-f', 'qcow2', disk_name, f'{disk_size}G']
                    out, err, code = popen_cmd(command=command)
                    if code == 0:
                        # print(out)
                        uot_string = []
                        for o in out.split("\n"):
                            uot_string.append(o.strip())
                        if disk.pop('new'):
                            disk['name'] = disk_name
                            disk['history'] = " ".join(command)
                            create_ed += 1
                    else:
                        pass
                        print(err)
                    disks_update.append(disk.copy())
            if create_ed > 0:
                vm_config['disks'] = disks_update
                with open(vm_yaml.__str__(), 'w', encoding='utf8') as f_obj:
                    f_obj.write(yaml.safe_dump(data={'qemu': vm_config}))
                os.chdir(curt_path)
                return True
            os.chdir(curt_path)
        return False

    def random_mac(self, prefix="52:54:00"):
        suffix = ':'.join(f'{random.randint(0, 255):02x}' for _ in range(3))
        # return f"{prefix}:{':'.join(suffix[i:i + 2] for i in range(0, 6, 2))}"
        return f'{prefix}:{suffix}'

    def find_qemu_process(self):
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
                match = re.search(r'\s-vnc\s(?:[^,\s:]+)?(:\d+)(?![^\s]?,to=\d+)', cmd)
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
                    mon = Monitor(port=int(monitor_port))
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

    def os_machine(self, vmconfig: dict) -> list:
        boot_mode = vmconfig['boot_mode']
        architecture = vmconfig['architecture']
        virtual_head = [
            '',
            '-name', vmconfig['name'],
            '-uuid', vmconfig['uuid'],
            '-boot', 'menu=on'
        ]
        if architecture in ['aarch64', 'AArch64']:
            virtual_head[0] = self.qemu_aarch64
            virtual_head.append('-machine')
            virtual_head.append('virt')

            aavmf_code = 'AAVMF_CODE.fd'
            aavmf_vars = 'AAVMF_VARS.fd'
            if not os.path.exists(aavmf_code):
                shutil.copy(self.qemu_aarch64_ovmf_code, aavmf_code)
            if not os.path.exists(aavmf_vars):
                shutil.copy(self.qemu_aarch64_ovmf_vars, aavmf_vars)

            virtual_head.append("-drive")
            virtual_head.append(f"file={aavmf_code},if=pflash,format=raw,unit=0,readonly=on")
            virtual_head.append("-drive")
            virtual_head.append(f"file={aavmf_vars},if=pflash,format=raw,unit=1")
            # virtual_head.append("-bios")
            # virtual_head.append(efi_f)
        elif architecture == 'x86_64':
            virtual_head[0] = self.qemu_x86_64
            virtual_head.append('-machine')
            virtual_head.append(self.self_machine)

            if boot_mode == 'UEFI':
                ovmf_code = 'OVMF_CODE.fd'
                ovmf_vars = 'OVMF_VARS.fd'
                if not os.path.exists(ovmf_code):
                    shutil.copy(self.qemu_amd64_ovmf_code, ovmf_code)
                if not os.path.exists(ovmf_vars):
                    shutil.copy(self.qemu_amd64_ovmf_vars, ovmf_vars)

                virtual_head.append('-drive')
                virtual_head.append(f'file={ovmf_code},if=pflash,format=raw,unit=0,readonly=on')
                virtual_head.append('-drive')
                virtual_head.append(f'file={ovmf_vars},if=pflash,format=raw,unit=1')
            elif boot_mode == 'BIOS':
                virtual_head.append('-smbios')
                virtual_head.append(f'type=1,uuid={vmconfig["uuid"]}')
        return virtual_head

    def os_compute(self, vmconfig: dict) -> list:
        cpu_sockets = vmconfig['cpu_sockets']
        cpu_cores = vmconfig['cpu_cores']
        maxcpus = cpu_sockets * cpu_cores
        memory_unit = vmconfig['memory_unit']
        if memory_unit == "GB":
            memory = vmconfig['memory'] * 1024
        else:
            memory = vmconfig['memory']
        compute = [
            "-cpu", "max",
            "-smp", f"cpus={maxcpus},sockets={cpu_sockets},cores={cpu_cores},maxcpus={maxcpus}",
            "-m", str(memory)
        ]
        return compute

    def os_pcieset(self, vmconfig) -> list:
        '''
        domain:bus:solt.func
        pci(e).0:
            addr=0x0: Null fo root bridge
            addr=0x1: for gpu/display
                    Dont Define: pci.0,addr=0x1
            addr=0x2: for virtio disks
            addr=0x3: for scsi disks
            addr=0x4: for sata disks/cdrom (32)
            addr=0x5: accessory (multifunction=on)
                pci(e).1.0
                    addr=0x0: pci(e).1.0 no use
                    addr=0x0: pci(e).1.1
                        CD/DVD (SATA)
                    addr=0x1: pci(e).1.2
                        CD/DVD (SCSI)
                    addr=0x2: pci(e).1.3
                    addr=0x3: pci(e).1.4
                        USB DEVICE
                    addr=0x4: pci(e).1.5
                        Serial DEVICE
                    addr=0x5: pci(e).1.6
                    addr=0x6: pci(e).1.7
            addr=0x6：for Network Adapter Device
                pci(e).x6
            addr=0x7：for block device disk
                pci(e).x7
            addr=0x8: (multifunction=on)
                pci(e).x8
            addr=0x9: (multifunction=on)
                pci(e).x9
            ...
            addr=0x11: for gpu/display 2
                    Dont Define: pci.0,addr=0x1
            ...
            addr=0xc : scsi cd/dvd
            addr=0xd : sata cd/dvd
            ...
            addr=0x1f
        :param vmconfig:
        :return:
        '''


        # '-device', f'pcie-pci-bridge,id=pcie.1,bus={self.PCIn},addr=0x11',
        # '-device', f'pcie-pci-bridge,id=pcie.2,bus={self.PCIn},addr=0x12',
        # '-device', f'pcie-pci-bridge,id=pcie.3,bus={self.PCIn},addr=0x13,chassis=13'
        pcieset_1 = [
            '-device', f'pcie-root-port,chassis=1,id=pcie.x5,bus={self.PCIn},multifunction=on,addr=0x5',
            '-device', f'pcie-root-port,chassis=9,id=pcie.x6,bus={self.PCIn},addr=0x6',
            '-device', f'pcie-root-port,chassis=10,id=pcie.x7,bus={self.PCIn},addr=0x7',
            '-device', f'pcie-root-port,chassis=11,id=pcie.x8,bus={self.PCIn},addr=0x8',
            # '-device', f'piix3,id=piix3,chassis=12,id=pcie.x9,bus={self.PCIn},addr=0x9',
        ]
        pcieset_2 = [dev for n in range(2, 9) for dev in ('-device', f'pcie-root-port,chassis={n},id=pcie.x5.{n},bus={self.PCIn},addr=0x5.0x{n - 1}')]
        # pcieset_3 = [dev for n in range(2, 9) for dev in ('-device', f'pcie-root-port,chassis={n+8},id=pcie.x6.{n},bus={self.PCIn},addr=0x6.0x{n - 1}')]
        # pcieset_4 = [dev for n in range(2, 9) for dev in ('-device', f'pcie-root-port,chassis={n+16},id=pcie.x7.{n},bus={self.PCIn},addr=0x7.0x{n - 1}')]
        self.device_args2cfg(pcieset_1 + pcieset_2)

        # pcieset_n = []
        # classis_n = 1
        # for addr in [5, 6, 7]:
        #     pcieset_n += [
        #         '-device', f'pcie-root-port,chassis={classis_n},id=pcie.x{addr},bus={self.PCIn},addr={hex(addr)},multifunction=on'
        #     ]
        #     classis_n += 1
        #     for n in range(2, 9):
        #         pcieset_n += [
        #             '-device', f'pcie-root-port,chassis={classis_n},id=pcie.x{addr}.{n},bus={self.PCIn},addr=0x{addr}.0x{n - 1}'
        #         ]
        #         classis_n += 1

        return ['-nodefaults', '-readconfig', self.pvirtcfg]

    def os_network(self, vmconfig: dict) -> list:
        networks = []
        networks_ori = vmconfig['networks']
        for ind in range(len(networks_ori)):
            if ind >=32:
                break
            net = networks_ori[ind]
            nic_id = net['id']
            nic_adapter = net['mode']
            if nic_adapter == 'virtio':
                adapter_name = 'virtio-net-pci'
            else:
                adapter_name = nic_adapter
            nic_mac = self.random_mac()
            if net['groupport'] == 'user':
                networks.append('-netdev')
                networks.append(f'type=user,id=nicid{nic_id}')
                networks.append('-device')
                networks.append(f'{adapter_name},mac={nic_mac},id=nd{nic_id},netdev=nicid{nic_id},bus=pcie.x6,addr={hex(ind)}')
            else:
                pass
        self.device_args2cfg(pcieset=networks)
        return networks

    def os_diskdrive(self, vmconfig: dict) -> list:
        '''bus=pci.0,addr=0x2/0x3/0x4'''
        diskdrive = []
        disks = vmconfig['disks']
        cdroms = vmconfig['cdroms']
        virtio_disks = []
        scsi_disks = []
        sata_disks = []
        ide_disks = []
        virtio_cdroms = []
        scsi_cdroms = []
        sata_cdroms = []
        ide_cdroms = []
        bootindex = 100

        for dsk in disks:
            ds_mode = dsk['mode']
            ds_name = dsk['name']
            if ds_mode == 'VirtIO':
                virtio_disks.append(ds_name)
            elif ds_mode == 'SCSI':
                scsi_disks.append(ds_name)
            elif ds_mode == 'SATA':
                sata_disks.append(ds_name)
            elif ds_mode == 'IDE':
                ide_disks.append(ds_name)

        for cdvd in cdroms:
            cdvd_mode = cdvd['mode']
            cdvd_file = cdvd['file']
            if vmconfig['architecture'] == 'x86_64':
                if cdvd_mode == 'VirtIO':
                    virtio_cdroms.append(cdvd_file)
                elif cdvd_mode == 'SCSI':
                    scsi_cdroms.append(cdvd_file)
                elif cdvd_mode == 'SATA':
                    sata_cdroms.append(cdvd_file)
                elif cdvd_mode == 'IDE':
                    ide_cdroms.append(cdvd_file)
            elif vmconfig['architecture'] in ['aarch64', 'AArch64']:
                if cdvd_mode == 'VirtIO':
                    scsi_cdroms.append(cdvd_file)
                elif cdvd_mode == 'SCSI':
                    scsi_cdroms.append(cdvd_file)
                elif cdvd_mode == 'SATA':
                    scsi_cdroms.append(cdvd_file)
                elif cdvd_mode == 'IDE':
                    scsi_cdroms.append(cdvd_file)

        if virtio_disks:
            for ind, disk in enumerate(virtio_disks):
                # """PCI.0,addr=0x2"""
                if ind >= 32:
                    break
                diskdrive.append('-drive')
                diskdrive.append(f'file={disk},if=none,id=drive-virtio{ind},format=qcow2,cache=none,aio=native')
                diskdrive.append('-device')
                diskdrive.append(f'virtio-blk-pci,id=virtio{ind},drive=drive-virtio{ind},bus=pcie.x7,addr={hex(ind)}')

        if scsi_disks:
            diskdrive.append('-device')
            diskdrive.append(f'lsi,id=lsi0,bus={self.PCIn},addr=0x3')
            for ind, disk in enumerate(scsi_disks):
                # """PCI.0,addr=0x3"""
                if ind >= (15*8):
                    break
                x = int(ind // 15)
                y = int(ind % 8)
                diskdrive.append('-drive')
                diskdrive.append(f'file={disk},if=none,id=drive-scsi{ind},format=qcow2,cache=none,aio=native')
                diskdrive.append('-device')
                diskdrive.append(f'scsi-hd,bus=lsi0.0,channel=0,scsi-id={x},lun={y},drive=drive-scsi{ind},id=scsi{ind}')

        if sata_disks:
            diskdrive.append('-device')
            diskdrive.append(f'ahci,id=ahci0,bus={self.PCIn},addr=0x4')
            for ind, disk in enumerate(sata_disks):
                # """PCI.0,addr=0x4"""
                if ind >= 32:
                    break
                disk = sata_disks[ind]
                diskdrive.append('-drive')
                diskdrive.append(f'file={disk},if=none,id=drive-sata{ind},aio=native,format=qcow2,cache=none')
                diskdrive.append('-device')
                diskdrive.append(f'ide-hd,bus=ahci0.0,drive=drive-sata{ind},id=sata{ind}')

        if ide_disks:
            for ind, disk in enumerate(ide_disks):
                # """PCI.0"""
                if ind >= 2:
                    break
                diskdrive.append('-drive')
                diskdrive.append(f'file={disk},if=none,id=disk-ide{ind},aio=native,format=qcow2,cache=none')
                diskdrive.append('-device')
                diskdrive.append(f'ide-hd,bus=ide.0,unit={ind},drive=disk-ide{ind},id=ide{ind},bootindex={bootindex}')
                bootindex += 1

        if ide_cdroms:
            for ind, cdrom in enumerate(ide_cdroms):
                if ind >= 2:
                    break
                cdrom = ide_cdroms[ind]
                diskdrive.append('-drive')
                diskdrive.append(f'file={cdrom},if=none,id=cdrom-ide{ind},media=cdrom,readonly=on')
                diskdrive.append('-device')
                diskdrive.append(f'ide-cd,bus=ide.1,unit={ind},drive=cdrom-ide{ind},id=cdide{ind},bootindex={bootindex}')
                bootindex += 1

        if sata_cdroms:
            diskdrive.append('-device')
            diskdrive.append(f'ich9-ahci,id=ihci1,bus={self.PCIn},addr=0xc')
            # diskdrive.append('ich9-ahci,id=ihci1,bus=pcie.x8,addr=0x1')
            for ind, cdrom in enumerate(sata_cdroms):
                if ind >= 32:
                    break
                diskdrive.append('-drive')
                diskdrive.append(f'file={cdrom},if=none,id=ata-cdr{ind},media=cdrom,readonly=on,format=raw')
                diskdrive.append('-device')
                diskdrive.append(f'ide-cd,bus=ihci1.{ind},drive=ata-cdr{ind},id=sata-cd{ind}')

        if scsi_cdroms:
            diskdrive.append('-device')
            diskdrive.append(f'virtio-scsi-pci,id=cd-scsi0,bus={self.PCIn},addr=0xd')
            # diskdrive.append(f'virtio-scsi-pci,id=cd-scsi0,bus=pcie.x8,addr=0x2')
            for ind, cdrom in enumerate(scsi_cdroms):

                if ind >= (15*8):
                    break
                x = int(ind // 15)
                y = int(ind % 8)
                diskdrive.append('-drive')
                diskdrive.append(f'file={cdrom},if=none,id=scsi-cdr{ind},media=cdrom,readonly=on,format=raw')
                diskdrive.append('-device')
                diskdrive.append(f'scsi-cd,bus=cd-scsi0.0,channel=0,scsi-id={x},lun={y},drive=scsi-cdr{ind},id=scsi-cd{ind}')
        self.device_args2cfg(pcieset=diskdrive)
        return diskdrive

    def os_vnc(self, vmconfig: dict) -> list:
        min_port = 15700
        find_port = []
        listen_ed = []
        for conn in psutil.net_connections(kind='tcp'):
            if conn.status == psutil.CONN_LISTEN:
                port = conn.laddr.port
                listen_ed.append(port)
        for n_port in range(min_port, 65535, 1):
            if n_port not in listen_ed:
                find_port.append(n_port)
                if len(find_port) == 2:
                    break
        return [
            '-vnc', f'127.0.0.1:1,to=500,password=off,connections=1,share=force-shared,websocket=127.0.0.1:{find_port[0]}',
            '-monitor', f'tcp:localhost:{find_port[1]},server=on,wait=off'
            # '-qmp', f'tcp:localhost:{find_port[1]},server=on,wait=off',
        ]
        # if  vmconfig['os_family'] == 'Windows':
        #     return ["-vnc", f"127.0.0.1:1,to=500,password=off,websocket=127.0.0.1:{find_port[0]}"]
        # else:
        #     return [
        #         '-display',
        #         f'vnc=127.0.0.1:1,to=500,id=display0,display=vga0,password=off,websocket=127.0.0.1:{find_port[0]}',
        #     ]

    def os_accessory(self, vmconfig: dict) -> list:
        '''
        :param vmconfig:
        :return:
        '''

        usb_pci_define= [
            '-device', f'ich9-usb-ehci1,id=usb,bus=pcie.x5,addr=0x5.0x5',
            '-device', f'ich9-usb-uhci1,masterbus=usb.0,firstport=0,bus=pcie.x5,multifunction=on,addr=0x5',
            '-device', 'usb-tablet,id=input1,bus=usb.0,port=2'
         ]

        if vmconfig['architecture'] == 'x86_64':
            accessory = [
                # "-vga", "std",
                # "-device", f"qxl-vga,id=video0,ram_size=16777216,vgamem_mb=16,bus={self.PCIn},addr={hex(11)}",
                # "-device", f"secondary-vga,id=vga0,ram_size=16777216,vgamem_mb=16,bus={self.PCIn},addr={hex(11)}",
                '-device', f'vmware-svga,id=vga1,vgamem_mb=16,bus={self.PCIn},addr=0x11',
                # '-device', f'cirrus-vga,id=vga2,vgamem_mb=16,bus={self.PCIn},addr={hex(11)}',
                # '-device', f'VGA,id=vga3,vgamem_mb=16,bus={self.PCIn},addr={hex(11)}',
            ] + usb_pci_define
            pass
            # '''显卡要独占一个pci一级槽位'''
            # this config for machine pc, not q35.
        else:
            accessory = [
                '-device', f'vmware-svga,id=vga1,vgamem_mb=16,bus={self.PCIn},addr=0x11',
            ] + usb_pci_define

        if vmconfig['os_family'] == 'Windows':
            return accessory
        accessory.append('-device')
        accessory.append(f'virtio-serial-pci,id=serial0,bus=pcie.x5,addr=0x0')
        self.device_args2cfg(pcieset=accessory)

        accessory2 = []
        accessory2.append('-serial')
        accessory2.append('vc')
        # if vmconfig['architecture'] == 'aarch64':
        #     accessory2.append('-vga')
        #     accessory2.append('std')
        return accessory2

    def boot_function(self, define_yaml: str) -> bool:
        vmconfig = self.define_function(define_yaml=define_yaml)
        if not vmconfig:
            return False
        curt_path = os.getcwd()
        if self.pvirt_vm_home:
            os.chdir(self.pvirt_vm_home)
        else:
            return False

        args_machine = self.os_machine(vmconfig)
        args_compute = self.os_compute(vmconfig)
        args_pcieset = self.os_pcieset(vmconfig)
        args_diskdrive = self.os_diskdrive(vmconfig)
        args_network = self.os_network(vmconfig)
        args_vnc = self.os_vnc(vmconfig)
        args_accessory = self.os_accessory(vmconfig)

        boot_cmd = args_machine + args_compute + args_pcieset + args_accessory + args_vnc
        # print(boot_cmd)
        print(" ".join(boot_cmd))
        out, err, code = popen_cmd(command=boot_cmd)
        # ...
        print('QEMU:')
        os.chdir(curt_path)
        if code == 0:
            print(out)
            return True
        else:
            print(err)
            return False

    def poweron_function(self, define_yaml):
        vmconfig = self.define_function(define_yaml=define_yaml)
        if not vmconfig:
            return False
        curt_path = os.getcwd()
        if self.pvirt_vm_home:
            os.chdir(self.pvirt_vm_home)
        else:
            return False

        args_machine = self.os_machine(vmconfig)
        args_compute = self.os_compute(vmconfig)
        args_pcieset = self.os_pcieset(vmconfig)
        args_diskdrive = self.os_diskdrive(vmconfig)
        args_network = self.os_network(vmconfig)
        args_vnc = self.os_vnc(vmconfig)
        args_accessory = self.os_accessory(vmconfig)

        boot_cmd = args_machine + args_compute + args_pcieset + args_accessory + args_vnc
        print(boot_cmd)
        print(" ".join(boot_cmd))
        out, err, code = popen_cmd(command=boot_cmd)
        # ...
        print('QEMU:')
        os.chdir(curt_path)
        if code == 0:
            print(out)
            return True
        else:
            print(err)
            return False

    def vsystem_function(self, define_yaml, action_name):
        print('pVirt Class', action_name)
        vmconfig = self.define_function(define_yaml=define_yaml)
        if not vmconfig:
            return False
        curt_path = os.getcwd()
        if self.pvirt_vm_home:
            os.chdir(self.pvirt_vm_home)
        else:
            return False
        vm_name = vmconfig['name']
        vm_uuid = vmconfig['uuid']
        data = ''
        # print(action_name)
        self_procinfo = {}
        for vmis in self.find_qemu_process():
            if (vm_name in vmis['cmdline']) and (vm_uuid in  vmis['cmdline']):
                self_procinfo = vmis
                break

        if self_procinfo:
            if action_name == 'kill':
                pid = self_procinfo['pid']
                try:
                    print('kill', pid)
                    p = psutil.Process(pid)
                    p.terminate()  # 优雅终止
                    # p.kill()       # 强制杀死
                except:
                    pass
            else:
                monitor_port = self_procinfo['monitor_port']
                mon = Monitor(host='127.0.0.1', port=monitor_port)
                data = mon.netcat(action_name)
                # print(data)
        elif (self_procinfo == {}) or (not self_procinfo):
            if action_name == 'delete':
                vmdf = f'{vm_name}.yaml'
                if os.path.isfile(vmdf):
                    os.remove(vmdf)
                    for f in  ['AAVMF_CODE.fd', 'AAVMF_VARS.fd', 'OVMF_CODE.fd', 'OVMF_VARS.fd']:
                        if os.path.isfile(f):
                            os.remove(f)
        # ...
        os.chdir(curt_path)
        return data

    def poweroff_function(self, define_yaml):
        return self.vsystem_function(define_yaml, 'system_powerdown')
    def destroy_function(self, define_yaml):
        return self.vsystem_function(define_yaml, 'quit')
    def reset_function(self, define_yaml):
        return self.vsystem_function(define_yaml, 'system_reset')
    def stop_function(self, define_yaml):
        return self.vsystem_function(define_yaml, 'stop')
    def delete_function(self, define_yaml):
        return self.vsystem_function(define_yaml, 'delete')
    def kill_function(self, define_yaml):
        return self.vsystem_function(define_yaml, 'kill')

    def man(self):
        '''
        pci.0
            │
            ├── 0x3
            │   └── lsi0
            │       └── lsi0.0
            │           └── scsi0
            │
            ├── 0x4
            │   └── ahci0
            │       └── ahci0.0
            │           └── sata0
            │
            ├── 0x5
            │   ├── fn0 → pcie.x5
            │   │          └── USB EHCI @ 0x5.5
            │   │
            │   ├── fn1 → pcie.x5.2
            │   ├── fn2 → pcie.x5.3
            │   ├── fn3 → pcie.x5.4
            │   ├── fn4 → pcie.x5.5
            │   ├── fn5 → pcie.x5.6
            │   │          └── virtio-serial @ 0x0
            │   ├── fn6 → pcie.x5.7
            │   └── fn7 → pcie.x5.8
            │
            ├── 0x6
            │   └── pcie.x6
            │       ├── 0x0 → virtio-net nd0
            │       └── 0x1 → virtio-net nd1
            │
            ├── 0x7
            │   └── pcie.x7
            │       └── 0x0 → virtio-blk
            │
            ├── 0x8
            │   └── pcie.x8
            │       └── 0x1 → ich9-ahci
            │                    └── SATA CDROM
            │
            └── 0xb
                └── vmware-svga
        :return:
        '''
        pass

if __name__ == '__main__':
    pass
    q = pVirt()
    q.boot_function(define_yaml='D:\\pVirt-Datastore1\\pVirt-001-rhel-alt\\pVirt-001-rhel-alt.yaml')
