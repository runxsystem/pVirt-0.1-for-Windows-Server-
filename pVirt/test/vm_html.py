ui.html('''
    <div id="vm-table-container"></div>
    <div id="vm-context-menu" style="display:none; position:fixed; background:white; border:1px solid #ccc; z-index:1000;">
        <ul id="menu-list" style="list-style:none; margin:0; padding:4px;">
            <!-- 动态生成 -->
        </ul>
    </div>
''').props("dense sticky-header").classes("w-full flex-1 overflow-auto p-1").style("height: 40%")
# 加载 JS 脚本（通过 ui.run_javascript 或内联）
ui.run_javascript('''
    // 初始化表格
    async function loadVMs() {
        const resp = await fetch('/api/qemu/vms');
        const data = await resp.json();
        renderTable(data);
    }
    function renderTable(data) {
        const container = document.getElementById('vm-table-container');
        // 构建 HTML 表格（简单示例）
        let html = `<table class="custom-table">
            <thead><tr>
                <th>名称</th><th>架构</th><th>状态</th><th>运行</th>
                <th>CPU</th><th>内存</th><th>磁盘</th>
                <th>CPU占用</th><th>内存占用</th>
            </tr></thead><tbody>`;
        data.forEach(vm => {
            html += `<tr data-id="${vm.id}">
                <td>${vm.name}</td>
                <td>${vm.architecture}</td>
                <td>${vm.status}</td>
                <td>${vm.running ? '✔' : '✘'}</td>
                <td>${vm.cpu}</td>
                <td>${vm.memory}</td>
                <td>${vm.disk}</td>
                <td>${vm.cpu_usage}</td>
                <td>${vm.mem_usage}</td>
            </tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
        // 绑定事件
        container.querySelectorAll('tbody tr').forEach(tr => {
            tr.addEventListener('click', function(e) {
                // 取消其他行高亮
                container.querySelectorAll('tbody tr').forEach(r => r.classList.remove('selected'));
                this.classList.add('selected');
                // 可通知后端或更新状态
                const id = this.dataset.id;
                //console.log(id);
                // 调用 Python 函数（通过 nicegui 对象）
                // nicegui.notify(`选中 VM ${id}`);
            });
            tr.addEventListener('contextmenu', function(e) {
                e.preventDefault();
                const id = this.dataset.id;
                const vm = data.find(d => d.id == id);
                showContextMenu(e.clientX, e.clientY, vm);
            });
        });
    }
    function showContextMenu(x, y, vm) {
        const menu = document.getElementById('vm-context-menu');
        const list = document.getElementById('menu-list');
        list.innerHTML = '';
        const actions = vm.running ? ["''' + '", "'.join(
    [t("poweroff"), t("destroy"), t("reset"), t("console")]) + '''"] : ["''' + '", "'.join(
    [t("poweron"), t("delete")]) + '''"];
        // actions.push('删除');
        actions.forEach(action => {
            const li = document.createElement('li');
            li.textContent = action;
            li.style.cursor = 'pointer';
            li.style.padding = '2px 8px';
            li.addEventListener('click', function() {
                action_code = {'关机': 'poweroff', 'PowerOff': 'poweroff', '强制停止': 'destroy', 'Destroy': 'destroy', '重启': 'reset', 'Reset': 'reset', '控制台': 'console', 'Console': 'console', '开机': 'poweron', 'PowerOn': 'poweron', '删除': 'delete', 'Delete': 'delete'};
                // 调用后端 API
                fetch('/api/qemu/action', {
                    method: 'POST',
                    headers: {'Content-Type':'application/json'},
                    body: JSON.stringify({id: vm.id, name: vm.name, action: action_code[action]})
                }).then(res => res.json()).then(() => {
                    // nicegui.notify(`${vm.name} ${action} 成功`);
                    loadVMs(); // 刷新表格
                });
                menu.style.display = 'none';
            });
            list.appendChild(li);
        });
        menu.style.left = x + 'px';
        menu.style.top = y + 'px';
        menu.style.display = 'block';
    }
    // 点击其他地方隐藏菜单
    document.addEventListener('click', function() {
        document.getElementById('vm-context-menu').style.display = 'none';
    });
    loadVMs();
''')
# 样式（可选）
ui.add_head_html('''
    <style>
        .custom-table { border-collapse: collapse; width: 100%; font-size: 13px; }
        .custom-table th, .custom-table td { padding: 4px 8px; border: 1px solid #ddd; }
        .custom-table thead { background: #ffffff; color: black; position: sticky; top: 0; z-index: 2; }
        .custom-table tbody tr { cursor: pointer; }
        .custom-table tbody tr:hover { background: #f5f5f5; }
        .custom-table tbody tr.selected { background: #1d334f; color: white; }
    </style>
''')