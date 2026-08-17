from nicegui import ui, app, context
import random
from layout.main_layout import main_layout
from auth.middleware import require_login
from i18n.lang import t
from config import HOSTNAME

# ---------- 模拟虚拟机数据 ----------
def generate_vms():
    vms = []
    statuses = ['运行中', '已停止', '暂停']
    for i in range(1, 11):
        running = random.choice([True, False])
        vms.append({
            'id': i,
            'name': f'VM-{i:02d}',
            'status': '运行中' if running else '已停止',
            'running': running,
            'cpu': random.randint(1, 4),
            'memory': random.choice([2, 4, 8, 16]),
            'disk': random.choice([50, 100, 200, 500]),
            'cpu_percent': random.randint(0, 80),
            'mem_percent': random.randint(0, 90),
        })
    return vms


# ---------- 主布局（假设已存在，此处给出占位） ----------
def vm_layout(content):
    # 这里是您已有的布局，为了演示，这里简单包装
    with ui.column().classes('w-full h-screen'):
        with ui.row().classes('w-full flex-1 overflow-hidden'):
            # 左侧菜单（占位）
            with ui.column().classes('w-56 bg-gray-200 p-2'):
                ui.label('菜单').classes('text-lg')
            # 右侧内容
            with ui.column().classes('flex-1 p-2 overflow-auto'):
                content()


# ---------- Dashboard 页面 ----------
@ui.page('/vmt6')
@require_login
def vmt6():
    def content():
        # =========================
        # 模拟数据
        # =========================
        def generate_vms():
            vms = []
            for i in range(1, 11):
                running = random.choice([True, False])
                vms.append({
                    'id': i,
                    'name': f'VM-{i:02d}',
                    'status': '运行中' if running else '已停止',
                    'running': running,
                    'cpu': random.randint(1, 4),
                    'memory': f"{random.choice([2, 4, 8, 16])}G",
                    'disk': f"{random.choice([50, 100, 200, 500])}G",
                    'cpu_percent': random.randint(0, 80),
                    'mem_percent': random.randint(0, 90),
                    'cpu_usage': f"{random.randint(0, 80)}%",
                    'mem_usage': f"{random.randint(0, 90)}%",
                })
            return vms

        vm_data = generate_vms()
        selected_id = None

        # =========================
        # 全局CSS
        # =========================
        ui.add_head_html("""
        <style>
            /* 全局紧凑风格 */
            body {
                font-family: "Microsoft YaHei", Arial;
                font-size: 13px;
                margin: 0;
                padding: 0;
                overflow: hidden;
                height: 100vh;
            }
            /* 所有按钮 */
            .q-btn {
                min-height: 28px !important;
                height: 28px !important;
                padding-left: 10px !important;
                padding-right: 10px !important;
                font-size: 13px !important;
            }
            /* 表格 */
            .q-table {
                font-size: 13px;
            }
            .q-table thead tr {
                height: 30px;
            }
            .q-table tbody tr {
                height: 30px;
            }
            .q-table td, .q-table th {
                padding: 3px 8px !important;
            }
            /* 紧凑间隙 */
            .compact-gap {
                gap: 4px !important;
            }
            /* 分割线 */
            .splitter {
                height: 5px;
                background: #d0d0d0;
                cursor: row-resize;
                flex-shrink: 0;
            }
            .splitter:hover {
                background: #888;
            }
            /* VM选中高亮 */
            .vm-selected {
                background: #dbeafe !important;
            }
            .vm-selected .q-table__sortable {
                background: #dbeafe !important;
            }
        </style>
        """)

        # =========================
        # 创建表格（带行点击和右键菜单）
        # =========================
        def create_table():
            columns = [
                {"name": "id", "label": "ID", "field": "id", "align": "center"},
                {"name": "name", "label": "名称", "field": "name"},
                {"name": "status", "label": "状态", "field": "status"},
                {"name": "running", "label": "运行", "field": "running", "align": "center"},
                {"name": "cpu", "label": "CPU", "field": "cpu"},
                {"name": "memory", "label": "内存", "field": "memory"},
                {"name": "disk", "label": "磁盘", "field": "disk"},
                {"name": "cpu_usage", "label": "CPU占用", "field": "cpu_usage"},
                {"name": "mem_usage", "label": "内存占用", "field": "mem_usage"},
            ]

            rows = []
            for vm in vm_data:
                rows.append({
                    "id": vm["id"],
                    "name": vm["name"],
                    "status": vm["status"],
                    "running": "✔" if vm["running"] else "✘",
                    "cpu": vm["cpu"],
                    "memory": vm["memory"],
                    "disk": vm["disk"],
                    "cpu_usage": vm["cpu_usage"],
                    "mem_usage": vm["mem_usage"],
                    "_raw": vm,  # 保存原始数据
                })

            table = ui.table(
                columns=columns,
                rows=rows,
                row_key="id",
                selection="single",
            ).classes("w-full")
            table.props("dense")

            # 行点击事件（高亮）
            def on_row_click(e):
                global selected_id
                row_data = e.args[1]
                selected_id = row_data["id"]
                # 清除所有行的高亮
                ui.run_javascript("""
                    document.querySelectorAll('.q-table tbody tr').forEach(el => {
                        el.classList.remove('vm-selected');
                    });
                """)
                # 高亮当前行
                ui.run_javascript(f"""
                    document.querySelectorAll('.q-table tbody tr').forEach(el => {{
                        const cells = el.querySelectorAll('td');
                        if (cells.length > 0 && cells[0].textContent.trim() === '{selected_id}') {{
                            el.classList.add('vm-selected');
                        }}
                    }});
                """)
                ui.notify(f"选择 VM {selected_id}")

            table.on("rowClick", on_row_click)

            # 右键菜单
            def on_context_menu(e):
                row_data = e.args[1]
                vm = row_data["_raw"]
                menu = ui.menu()
                if vm["running"]:
                    items = ["关机", "强制停止", "重启"]
                else:
                    items = ["开机"]
                items += ["控制台", "删除"]

                for action in items:
                    menu.item(action, lambda x=action: ui.notify(f"{vm['name']} : {x}"))
                menu.open(e)

            table.on("rowContextmenu", on_context_menu)

            # 修复选中高亮（初始加载时如果有选中）
            if selected_id is not None:
                ui.timer(0.1, lambda: ui.run_javascript(f"""
                    document.querySelectorAll('.q-table tbody tr').forEach(el => {{
                        const cells = el.querySelectorAll('td');
                        if (cells.length > 0 && cells[0].textContent.trim() === '{selected_id}') {{
                            el.classList.add('vm-selected');
                        }}
                    }});
                """), once=True)

            return table

        # =========================
        # 主布局
        # =========================
        with ui.column().classes("w-full h-screen p-0 m-0 gap-0"):
            # ----- 上半区（表格） -----
            with ui.column().classes("w-full overflow-auto border p-1").style("height: 50%") as top_area:
                # 工具栏
                with ui.row().classes("w-full items-center compact-gap"):
                    ui.button("创建虚拟机", icon="add", on_click=lambda: ui.notify("创建虚拟机"))
                    ui.button("刷新", icon="refresh", on_click=lambda: ui.notify("已刷新"))

                # 表格
                create_table()

            # ----- 分割线 -----
            divider = ui.element("div").classes("splitter")

            # ----- 下半区（固定内容） -----
            with ui.column().classes("w-full flex-1 overflow-auto border p-2"):
                ui.label("系统日志 / 节点资源").classes("text-sm font-bold")
                ui.separator()
                for i in range(20):
                    ui.label(f"行 {i + 1}: 固定内容，可滚动查看。").classes("text-xs")

        # =========================
        # 分割线拖动逻辑
        # =========================
        def init_splitter():
            ui.run_javascript("""
                (function() {
                    var divider = document.querySelector('.splitter');
                    if (!divider) return;
                    var topArea = divider.previousElementSibling;
                    if (!topArea) return;
                    var drag = false;

                    divider.onmousedown = function(e) {
                        drag = true;
                        e.preventDefault();
                    };

                    document.onmouseup = function() {
                        drag = false;
                    };

                    document.onmousemove = function(e) {
                        if (!drag) return;
                        var h = e.clientY;
                        var minHeight = 150;
                        var maxHeight = window.innerHeight - 120;
                        if (h < minHeight) h = minHeight;
                        if (h > maxHeight) h = maxHeight;
                        topArea.style.height = h + "px";
                    };
                })();
            """)

        ui.timer(0.5, init_splitter, once=True)

    main_layout(content, "/vmt6")

