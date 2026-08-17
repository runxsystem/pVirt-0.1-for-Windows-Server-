from nicegui import ui


# =========================
# 模拟资源
# =========================

NODES = [
    "pve01",
    "pve02",
]

ISO_LIST = [
    "",
    "ubuntu-24.04.iso",
    "debian-12.iso",
    "windows-server-2022.iso"
]

STORAGE_LIST = [
    "local-lvm",
    "ceph-pool",
]


HOST_CPU_THREADS = 64
HOST_MEMORY_MB = 128 * 1024


# =========================
# VM配置对象
# =========================

class VMConfig:

    def __init__(self):

        self.data = {

            "node": "pve01",
            "vmid": 100,
            "name": "",

            "iso": "",

            "bios": "seabios",
            "machine": "q35",

            "disk": [],

            "cpu": {
                "socket": 1,
                "cores": 2
            },

            "memory": 2048,

            "network": {
                "bridge": "vmbr0"
            }
        }



# =========================
# 创建窗口
# =========================

def create_vm_dialog():


    cfg = VMConfig()


    dialog = ui.dialog()


    with dialog:

        with ui.card().classes(
            """
            w-[720px]
            h-[560px]
            p-0
            bg-[#0b172a]
            text-white
            """
        ):


            # =================
            # 标题
            # =================

            with ui.row().classes(
                """
                w-full
                p-2
                bg-[#111827]
                """
            ):

                ui.label(
                    "创建：虚拟机"
                ).classes(
                    "text-base"
                )



            # =================
            # Step
            # =================

            stepper = ui.stepper(
                value=1
            ).classes(
                "w-full"
            )


            with stepper:


                with ui.step(
                    "常规"
                ):

                    general_page(cfg)


                with ui.step(
                    "操作系统"
                ):

                    os_page(cfg)


                with ui.step(
                    "系统"
                ):

                    system_page(cfg)



                with ui.step(
                    "磁盘"
                ):

                    disk_page(cfg)



                with ui.step(
                    "CPU"
                ):

                    cpu_page(cfg)



                with ui.step(
                    "内存"
                ):

                    memory_page(cfg)



                with ui.step(
                    "网络"
                ):

                    network_page(cfg)



                with ui.step(
                    "确认"
                ):

                    confirm_page(cfg)



            # =================
            # footer
            # =================

            with ui.row().classes(
                """
                w-full
                justify-between
                p-2
                bg-[#111827]
                """
            ):


                ui.button(
                    "帮助"
                ).props(
                    "dense flat"
                )


                with ui.row():

                    ui.checkbox(
                        "高级"
                    )


                    ui.button(
                        "返回"
                    ).props(
                        "dense"
                    )


                    ui.button(
                        "下一步",
                        on_click=lambda:
                        print(cfg.data)
                    ).props(
                        "dense"
                    )



    dialog.open()



# =========================
# 页面1 常规
# =========================

def form_row(title):

    with ui.row().classes(
        "items-center w-full gap-2"
    ):

        ui.label(
            title
        ).classes(
            "w-24 text-sm"
        )

        return ui.row()



def general_page(cfg):


    with ui.column().classes(
        "w-full p-2 gap-1"
    ):

        with ui.row().classes(
            "items-center"
        ):

            ui.label(
                "节点:"
            ).classes(
                "w-24"
            )

            ui.select(
                NODES,
                value="pve01"
            ).classes(
                "w-64"
            )



        with ui.row().classes(
            "items-center"
        ):

            ui.label(
                "VM ID:"
            ).classes(
                "w-24"
            )

            ui.number(
                value=100
            ).classes(
                "w-64"
            )



        with ui.row().classes(
            "items-center"
        ):

            ui.label(
                "名称:"
            ).classes(
                "w-24"
            )

            ui.input().classes(
                "w-64"
            )


        ui.separator()


        ui.checkbox(
            "开机自动启动"
        )



# =========================
# 页面2 OS
# =========================

def os_page(cfg):

    with ui.column().classes(
        "p-2 gap-1"
    ):


        with ui.row():

            ui.label(
                "ISO:"
            ).classes(
                "w-24"
            )


            ui.select(
                ISO_LIST
            ).classes(
                "w-64"
            )



        ui.label(
            "Guest OS"
        )

        ui.radio(
            {
                "linux":"Linux",
                "windows":"Windows"
            },
            value="linux"
        )



# =========================
# 系统
# =========================

def system_page(cfg):

    with ui.column().classes(
        "p-2 gap-1"
    ):

        ui.select(
            [
                "SeaBIOS",
                "UEFI"
            ],
            value="SeaBIOS",
            label="BIOS"
        ).classes(
            "w-64"
        )


        ui.select(
            [
                "i440fx",
                "q35"
            ],
            value="q35",
            label="Machine"
        ).classes(
            "w-64"
        )



# =========================
# 磁盘
# =========================

def disk_page(cfg):

    with ui.column().classes(
        "p-2 gap-1"
    ):


        ui.select(
            STORAGE_LIST,
            value="local-lvm",
            label="Storage"
        ).classes(
            "w-64"
        )


        ui.select(
            [
                "virtio",
                "scsi",
                "ide"
            ],
            value="virtio",
            label="Bus"
        ).classes(
            "w-64"
        )


        ui.number(
            value=32,
            label="Size GB"
        ).classes(
            "w-64"
        )



# =========================
# CPU
# =========================

def cpu_page(cfg):


    with ui.column().classes(
        "p-2 gap-1"
    ):


        socket = ui.number(
            value=1,
            label="Socket"
        ).classes(
            "w-64"
        )


        core = ui.number(
            value=2,
            label="Core"
        ).classes(
            "w-64"
        )


        ui.label(
            f"最大线程:{HOST_CPU_THREADS}"
        )



# =========================
# 内存
# =========================

def memory_page(cfg):

    with ui.column().classes(
        "p-2"
    ):

        ui.number(
            value=4096,
            label="Memory MB"
        ).classes(
            "w-64"
        )


        ui.label(
            f"剩余:{HOST_MEMORY_MB} MB"
        )



# =========================
# 网络
# =========================

def network_page(cfg):

    with ui.column().classes(
        "p-2"
    ):

        ui.select(
            [
                "vmbr0",
                "vmbr1"
            ],
            value="vmbr0",
            label="Bridge"
        ).classes(
            "w-64"
        )



# =========================
# 确认
# =========================
import json
def confirm_page(cfg):

    ui.label(
        "配置确认"
    ).classes(
        "text-base"
    )


    ui.code(
        json.dumps(
            cfg.data,
            indent=4,
            ensure_ascii=False
        )
    ).classes(
        "w-full"
    )


# =========================
# Main
# =========================


ui.button(
    "创建虚拟机",
    on_click=create_vm_dialog
)


ui.run(
    title="pVirt",
    dark=True
)