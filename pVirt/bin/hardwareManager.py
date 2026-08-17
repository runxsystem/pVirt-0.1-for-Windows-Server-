from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


# ============================================================
# PCI 地址
# ============================================================

@dataclass(frozen=True)
class PCIAddress:
    bus: str
    addr: str

    def __str__(self):
        return f"{self.bus}@{self.addr}"


# ============================================================
# PCI 地址分配器
# ============================================================

class PCIAllocator:

    def __init__(
        self,
        bus: str = "pci.0",
        start: int = 0x2,
        end: int = 0x1F,
        reserved: Optional[set[int]] = None,
    ):
        self.bus = bus
        self.start = start
        self.end = end

        self.used = set()
        self.reserved = reserved or set()

    def reserve(self, addr: int):
        self.used.add(addr)

    def allocate(self) -> PCIAddress:

        for addr in range(self.start, self.end + 1):

            if addr in self.used:
                continue

            if addr in self.reserved:
                continue

            self.used.add(addr)

            return PCIAddress(
                bus=self.bus,
                addr=f"0x{addr:x}",
            )

        raise RuntimeError(
            f"PCI bus {self.bus} has no free slot"
        )


# ============================================================
# SCSI 地址
# ============================================================

@dataclass(frozen=True)
class SCSIAddress:
    channel: int
    scsi_id: int
    lun: int


# ============================================================
# SCSI Controller
# ============================================================

class SCSIController:

    def __init__(
        self,
        name: str,
        pci: PCIAddress,
        max_scsi_id: int = 15,
        max_lun: int = 255,
    ):

        self.name = name
        self.pci = pci

        self.max_scsi_id = max_scsi_id
        self.max_lun = max_lun

        self.used = set()

    def allocate(self) -> SCSIAddress:

        # pVirt 默认：
        #
        # channel = 0
        # lun = 0
        #
        # 每块磁盘占一个 SCSI ID

        channel = 0
        lun = 0

        for scsi_id in range(self.max_scsi_id + 1):

            address = SCSIAddress(
                channel=channel,
                scsi_id=scsi_id,
                lun=lun,
            )

            if address not in self.used:

                self.used.add(address)

                return address

        raise RuntimeError(
            f"SCSI controller {self.name} has no free SCSI ID"
        )


# ============================================================
# HardwareTopologyManager
# ============================================================

class HardwareTopologyManager:

    def __init__(self):

        # ----------------------------------------------------
        # PCI Bus
        # ----------------------------------------------------

        self.pci = PCIAllocator(
            bus="pci.0",

            # 从 0x2 开始
            start=0x2,

            # PCI bus 常用 slot 范围
            end=0x1f,
        )

        # ----------------------------------------------------
        # Controller
        # ----------------------------------------------------

        self.scsi_controllers: list[SCSIController] = []

        self.ahci = None
        self.ide = False

        # ----------------------------------------------------
        # QEMU 参数
        # ----------------------------------------------------

        self.args: list[str] = []

        # ----------------------------------------------------
        # 设备编号
        # ----------------------------------------------------

        self.disk_index = 0
        self.cdrom_index = 0
        self.nic_index = 0

    # ========================================================
    # 通用
    # ========================================================

    def add(self, *args):

        self.args.extend(args)

    # ========================================================
    # VirtIO Block
    # ========================================================

    def add_virtio_disk(
        self,
        filename: str,
        fmt: str = "qcow2",
    ):

        pci = self.pci.allocate()

        index = self.disk_index
        self.disk_index += 1

        drive_id = f"drive-virtio{index}"
        device_id = f"virtio{index}"

        self.add(
            "-drive",
            (
                f"file={filename},"
                f"if=none,"
                f"id={drive_id},"
                f"format={fmt},"
                f"cache=none,"
                f"aio=native"
            ),

            "-device",
            (
                f"virtio-blk-pci,"
                f"id={device_id},"
                f"drive={drive_id},"
                f"bus={pci.bus},"
                f"addr={pci.addr}"
            ),
        )

        return {
            "type": "virtio",
            "pci": pci,
            "id": device_id,
        }

    # ========================================================
    # VirtIO SCSI Controller
    # ========================================================

    def _get_scsi_controller(self):

        # 一个 PCI bus 上只创建一个 SCSI Controller

        if self.scsi_controllers:
            return self.scsi_controllers[0]

        pci = self.pci.allocate()

        controller = SCSIController(
            name="scsi0",
            pci=pci,
        )

        self.scsi_controllers.append(controller)

        self.add(
            "-device",
            (
                f"virtio-scsi-pci,"
                f"id=scsi0,"
                f"bus={pci.bus},"
                f"addr={pci.addr}"
            ),
        )

        return controller

    # ========================================================
    # SCSI Disk
    # ========================================================

    def add_scsi_disk(
        self,
        filename: str,
        fmt: str = "qcow2",
    ):

        controller = self._get_scsi_controller()

        scsi = controller.allocate()

        index = self.disk_index
        self.disk_index += 1

        drive_id = f"drive-scsi{index}"
        device_id = f"scsi{index}"

        self.add(
            "-drive",
            (
                f"file={filename},"
                f"if=none,"
                f"id={drive_id},"
                f"format={fmt},"
                f"cache=none,"
                f"aio=native"
            ),

            "-device",
            (
                f"scsi-hd,"
                f"id={device_id},"
                f"bus={controller.name}.{scsi.channel},"
                f"channel={scsi.channel},"
                f"scsi-id={scsi.scsi_id},"
                f"lun={scsi.lun},"
                f"drive={drive_id}"
            ),
        )

        return {
            "type": "scsi",
            "controller": controller.name,
            "scsi": scsi,
        }

    # ========================================================
    # AHCI Controller
    # ========================================================

    def _get_ahci(self):

        if self.ahci:
            return self.ahci

        pci = self.pci.allocate()

        self.ahci = {
            "id": "ahci0",
            "pci": pci,
        }

        self.add(
            "-device",
            (
                f"ich9-ahci,"
                f"id=ahci0,"
                f"bus={pci.bus},"
                f"addr={pci.addr}"
            ),
        )

        return self.ahci

    # ========================================================
    # SATA Disk
    # ========================================================

    def add_sata_disk(
        self,
        filename: str,
        fmt: str = "qcow2",
    ):

        ahci = self._get_ahci()

        index = self.disk_index
        self.disk_index += 1

        drive_id = f"drive-sata{index}"
        device_id = f"sata{index}"

        self.add(
            "-drive",
            (
                f"file={filename},"
                f"if=none,"
                f"id={drive_id},"
                f"format={fmt},"
                f"cache=none,"
                f"aio=native"
            ),

            "-device",
            (
                f"ide-hd,"
                f"bus={ahci['id']}.0,"
                f"unit={index},"
                f"drive={drive_id},"
                f"id={device_id}"
            ),
        )

        return {
            "type": "sata",
            "controller": ahci["id"],
            "unit": index,
        }

    # ========================================================
    # IDE Disk
    # ========================================================

    def add_ide_disk(
        self,
        filename: str,
        unit: int,
        fmt: str = "qcow2",
    ):

        if unit not in (0, 1):

            raise ValueError(
                "IDE bus supports unit 0/1"
            )

        if not self.ide:

            self.ide = True

            # nodefaults 下显式创建 IDE controller
            #
            # 这里先不自动创建 PCI controller，
            # 因为具体 machine 类型决定 IDE controller。
            #
            # 对 pc machine 通常使用 piix3/4。
            # 对 q35 通常使用 ich9-ahci + SATA，
            # 而不是传统 IDE。

        index = self.disk_index
        self.disk_index += 1

        drive_id = f"drive-ide{index}"
        device_id = f"ide{index}"

        self.add(
            "-drive",
            (
                f"file={filename},"
                f"if=none,"
                f"id={drive_id},"
                f"format={fmt},"
                f"cache=none,"
                f"aio=native"
            ),

            "-device",
            (
                f"ide-hd,"
                f"bus=ide.0,"
                f"unit={unit},"
                f"drive={drive_id},"
                f"id={device_id}"
            ),
        )

        return {
            "type": "ide",
            "bus": "ide.0",
            "unit": unit,
        }

    # ========================================================
    # IDE CDROM
    # ========================================================

    def add_ide_cdrom(
        self,
        filename: str,
        unit: int = 0,
    ):

        if unit not in (0, 1):

            raise ValueError(
                "IDE CDROM unit must be 0 or 1"
            )

        index = self.cdrom_index
        self.cdrom_index += 1

        drive_id = f"cdrom-ide{index}"
        device_id = f"ide-cd{index}"

        self.add(
            "-drive",
            (
                f"file={filename},"
                f"if=none,"
                f"id={drive_id},"
                f"media=cdrom,"
                f"format=raw"
            ),

            "-device",
            (
                f"ide-cd,"
                f"bus=ide.1,"
                f"unit={unit},"
                f"drive={drive_id},"
                f"id={device_id}"
            ),
        )

    # ========================================================
    # SCSI CDROM
    # ========================================================

    def add_scsi_cdrom(
        self,
        filename: str,
    ):

        controller = self._get_scsi_controller()

        scsi = controller.allocate()

        index = self.cdrom_index
        self.cdrom_index += 1

        drive_id = f"cdrom-scsi{index}"
        device_id = f"scsi-cd{index}"

        self.add(
            "-drive",
            (
                f"file={filename},"
                f"if=none,"
                f"id={drive_id},"
                f"media=cdrom,"
                f"format=raw"
            ),

            "-device",
            (
                f"scsi-cd,"
                f"id={device_id},"
                f"bus={controller.name}.{scsi.channel},"
                f"channel={scsi.channel},"
                f"scsi-id={scsi.scsi_id},"
                f"lun={scsi.lun},"
                f"drive={drive_id}"
            ),
        )

    # ========================================================
    # Network
    # ========================================================

    def add_network(
        self,
        mac: str,
        model: str = "virtio",
        netdev: str = "nic0",
        netdev_args: str = "user",
    ):

        model_map = {
            "virtio": "virtio-net-pci",
            "e1000": "e1000",
            "e1000e": "e1000e",
            "rtl8139": "rtl8139",
        }

        if model not in model_map:

            raise ValueError(
                f"Unsupported NIC model: {model}"
            )

        adapter = model_map[model]

        pci = self.pci.allocate()

        index = self.nic_index
        self.nic_index += 1

        self.add(
            "-netdev",
            f"{netdev_args},id={netdev}",

            "-device",
            (
                f"{adapter},"
                f"id=nic{index},"
                f"mac={mac},"
                f"netdev={netdev},"
                f"bus={pci.bus},"
                f"addr={pci.addr}"
            ),
        )

        return {
            "type": "network",
            "pci": pci,
            "id": f"nic{index}",
        }

    # ========================================================
    # VGA
    # ========================================================

    def add_vga(
        self,
        model: str = "VGA",
    ):

        pci = self.pci.allocate()

        self.add(
            "-device",
            (
                f"{model},"
                f"id=vga0,"
                f"bus={pci.bus},"
                f"addr={pci.addr}"
            ),
        )

        return pci

    # ========================================================
    # USB
    # ========================================================

    def add_usb(
        self,
        model: str = "qemu-xhci",
    ):

        pci = self.pci.allocate()

        self.add(
            "-device",
            (
                f"{model},"
                f"id=usb0,"
                f"bus={pci.bus},"
                f"addr={pci.addr}"
            ),
        )

        return pci

    # ========================================================
    # Serial
    # ========================================================

    def add_serial(
        self,
        serial_type: str = "vc",
    ):

        self.add(
            "-serial",
            serial_type,
        )

    # ========================================================
    # 输出 QEMU 参数
    # ========================================================

    def build(self) -> list[str]:

        return self.args.copy()

    # ========================================================
    # 输出 shell 命令
    # ========================================================

    def command_string(self) -> str:

        return " ".join(
            f'"{x}"' if " " in x else x
            for x in self.args
        )