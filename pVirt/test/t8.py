from nicegui import ui, app
import random, json

# 生成数据
def generate_vms():
    vms = []
    for i in range(1, 110):
        running = random.choice([True, False])
        vms.append({
            'id': i,
            'name': f'VM-{i:02d}',
            'status': '运行中' if running else '已停止',
            'running': running,
            'cpu': random.randint(1, 4),
            'memory': f"{random.choice([2,4,8,16])}G",
            'disk': f"{random.choice([50,100,200,500])}G",
            'cpu_usage': f"{random.randint(0,80)}%",
            'mem_usage': f"{random.randint(0,90)}%",
        })
    return vms

vm_data = generate_vms()

# API：获取数据
@app.get('/api/vms')
def get_vms():
    return vm_data

# API：执行操作
@app.post('/api/vm/action')
async def vm_action(data: dict):
    vm_id = data.get('id')
    action = data.get('action')
    # 查找并修改 vm_data（实际中需持久化）
    for vm in vm_data:
        if vm['id'] == vm_id:
            if action == 'poweron':
                vm['running'] = True
                vm['status'] = '运行中'
            elif action == 'poweroff':
                vm['running'] = False
                vm['status'] = '已停止'
            # ... 其他操作
            break
    return {'status': 'ok'}

# 页面：嵌入 HTML 容器
@ui.page('/')
def main():
    ui.html('''
        <div id="vm-table-container"></div>
        <div id="vm-context-menu" style="display:none; position:fixed; background:white; border:1px solid #ccc; z-index:1000;">
            <ul id="menu-list" style="list-style:none; margin:0; padding:4px;">
                <!-- 动态生成 -->
            </ul>
        </div>
    ''')
    # 加载 JS 脚本（通过 ui.run_javascript 或内联）
    ui.run_javascript('''
        // 初始化表格
        async function loadVMs() {
            const resp = await fetch('/api/vms');
            const data = await resp.json();
            renderTable(data);
        }
        function renderTable(data) {
            const container = document.getElementById('vm-table-container');
            // 构建 HTML 表格（简单示例）
            let html = `<table class="custom-table">
                <thead><tr>
                    <th>ID</th><th>名称</th><th>状态</th><th>运行</th>
                    <th>CPU</th><th>内存</th><th>磁盘</th>
                    <th>CPU占用</th><th>内存占用</th>
                </tr></thead><tbody>`;
            data.forEach(vm => {
                html += `<tr data-id="${vm.id}">
                    <td>${vm.id}</td>
                    <td>${vm.name}</td>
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
                    // 调用 Python 函数（通过 nicegui 对象）
                    nicegui.notify(`选中 VM ${id}`);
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
            const actions = vm.running ? ['关机','强制停止','重启','控制台'] : ['开机'];
            actions.push('删除');
            actions.forEach(action => {
                const li = document.createElement('li');
                li.textContent = action;
                li.style.cursor = 'pointer';
                li.style.padding = '2px 8px';
                li.addEventListener('click', function() {
                    // 调用后端 API
                    fetch('/api/vm/action', {
                        method: 'POST',
                        headers: {'Content-Type':'application/json'},
                        body: JSON.stringify({id: vm.id, action: action})
                    }).then(res => res.json()).then(() => {
                        nicegui.notify(`${vm.name} ${action} 成功`);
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
            .custom-table thead { background: #f0f0f0; position: sticky; top: 0; z-index: 2; }
            .custom-table tbody tr { cursor: pointer; }
            .custom-table tbody tr:hover { background: #f5f5f5; }
            .custom-table tbody tr.selected { background: #dbeafe; }
        </style>
    ''')
ui.run()