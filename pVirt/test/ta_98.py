from nicegui import ui


os_familys = ['Windows', 'Linux', 'Other']

os_versions = {
    "Windows": [
        "Microsoft MS-DOS",
        "Microsoft Windows 10",
        "Microsoft Windows 11",
        "Microsoft Windows Server 2019",
        "Microsoft Windows Server 2022",
        "Microsoft Windows Server 2025"
    ],
    "Linux": [
        "AlmaLinux",
        "CentOS 7",
        "CentOS 8",
        "Red Hat Enterprise Linux 8",
        "Red Hat Enterprise Linux 9",
        "Ubuntu Linux"
    ],
    "Other": [
        "FreeBSD 13",
        "FreeBSD 14 或更高版本",
        "VMware ESXi 7.x",
        "VMware ESXi 8.0 或更高版本"
    ]
}


config = {
    "os_family": "Linux",
    "os_version": "CentOS 7"
}


def family_changed(e):
    """
    OS Family变化事件
    """
    family = e.value
    config["os_family"] = family
    # 更新版本列表
    version_select.set_options(os_versions[family])
    # 默认选择第一个
    version_select.value = os_versions[family][0]
    config["os_version"] = version_select.value

def version_changed(e):
    """
    OS Version变化事件
    """
    config["os_version"] = e.value
    print(config)

with ui.card().classes("w-96"):
    ui.label("Operating System")
    family_select = ui.select( os_familys, value=config["os_family"], label="OS Family", ).props("dense outlined").classes("w-full text-black")
    version_select = ui.select( os_versions[config["os_family"]], value=config["os_version"], label="OS Version", ).props("dense outlined").classes("w-full text-black")

    family_select.on_value_change(family_changed)
    version_select.on_value_change(version_changed)



ui.run()