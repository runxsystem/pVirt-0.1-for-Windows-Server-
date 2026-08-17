from nicegui import ui

os_familys = ['Windows', 'Linux', 'Other']

os_versions = {
    "Windows": [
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


# 保存选择结果
config = {
    "os_family": "Linux",
    "os_version": "CentOS 7"
}


def create_version_select():

    html = f"""
    <select id="os_version"
        style="
            width:100%;
            height:38px;
            border:1px solid #aaa;
            border-radius:4px;
            padding:0 10px;
            color:black;
            background:white;
        "
        onchange="window.os_version_changed(this.value)"
    >
    </select>

    <script>

    const versions = {os_versions};

    function update_versions(family) {{

        let select = document.getElementById("os_version");

        select.innerHTML = "";

        versions[family].forEach(function(v) {{

            let option = document.createElement("option");

            option.value = v;
            option.text = v;

            select.appendChild(option);

        }});

    }}


    window.os_version_changed = function(value) {{

        // 回传给NiceGUI
        emitEvent("os_version_change", {{
            value:value
        }});

    }}


    update_versions("{config['os_family']}");

    </script>
    """

    version_html = ui.add_body_html(html)


    return version_html



with ui.card().classes("w-96"):

    ui.label("Operating System")

    family_select = ui.select(
        os_familys,
        value=config['os_family']
    ).props(
        'dense outlined'
    ).classes(
        'w-full text-black'
    )


    version_html = create_version_select()


    # 接收JS事件
    version_html.on(
        "os_version_change",
        lambda e: (
            config.update({
                "os_version": e.args["value"]
            }),
            print(
                "Selected:",
                config["os_family"],
                config["os_version"]
            )
        )
    )


    # family改变时刷新JS select
    family_select.on_value_change(
        lambda e:
            ui.run_javascript(
                f"update_versions('{e.value}')"
            )
    )



ui.run()