from nicegui import ui
import random
import json
# ============================
# 模拟VM数据
# ============================
def generate_vms():
    result = []
    for i in range(1,110):
        running = random.choice(
            [True,False]
        )
        result.append(
            {
                "id":i,
                "name":f"VM-{i:02d}",
                "status": "运行中" if running else "已停止",
                "running":running,
                "cpu":random.randint(1,8),
                "memory": f"{random.choice([2,4,8,16])}G",
                "disk": f"{random.choice([50,100,200,500])}G",
                "cpu_usage": f"{random.randint(0,80)}%",
                "mem_usage": f"{random.randint(0,90)}%",
            }
        )
    return result
vm_data = generate_vms()
# ============================
# CSS
# ============================
ui.add_head_html(
    """
    <style>
        body { font-size:13px; }
        /* 整体 */
        .vm-panel { width:100%; height:100%;}
        /* 工具栏 */
        .toolbar { height:32px; display:flex; align-items:center; gap:5px;}
        .toolbar button { height:26px; font-size:13px;}
        /* 表格滚动 */
        .table-box { height:400px; overflow:auto; border:1px solid #ccc;}
        /* 表格 */
        .vm-table { width:100%; border-collapse:collapse;}
        /* 表头 */
        .vm-table thead th { position:sticky; top:0; background:#fff; z-index:5; height:28px; border-bottom:1px solid #ccc;}
        /* 单元格 */
        .vm-table td { height:28px; padding:0 8px; text-align:center; border-bottom:1px solid #eee;}
        /* 鼠标 */
        .vm-table tbody tr:hover { background:#f1f5f9;}
        .vm-table tbody tr.selected { background:#bfdbfe;}
        /* 右键菜单 */
        .context-menu { position:fixed; display:none; background:white; border:1px solid #aaa; box-shadow: 0 2px 8px rgba(0,0,0,.25); z-index:99999; min-width:100px;}
        .context-menu div { height:24px; line-height:24px; padding:0 10px; cursor:pointer; font-size:13px;}
        .context-menu div:hover { background:#e5e7eb; }
        </style>
    """
)
# ============================
# HTML
# ============================
html = f"""
<div class="vm-panel">
    <div class="toolbar">
        <button onclick="refreshVM()">刷新</button>
        <button onclick="createVM()">创建虚拟机</button>
    </div>
    <div class="table-box">
        <table class="vm-table">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>名称</th>
                    <th>状态</th>
                    <th>运行</th>
                    <th>CPU</th>
                    <th>内存</th>
                    <th>磁盘</th>
                    <th>CPU占用</th>
                    <th>内存占用</th>
                </tr>
            </thead>
            <tbody id="vm-body">
            </tbody>
        </table>
    </div>
    <div id="vm-menu" class="context-menu"> </div>
</div>
"""
ui.html(html)
# ============================
# JS
# ============================
js = """
let vmList = %s;
function loadVM(){
    let body=document.getElementById("vm-body");
    body.innerHTML="";
    vmList.forEach(vm=>{
        let tr=document.createElement("tr");
        tr.dataset.id=vm.id;
        tr.innerHTML=`
<td>${vm.id}</td>
<td>${vm.name}</td>
<td>${vm.status}</td>
<td>${vm.running?'✔':'✘'}</td>
<td>${vm.cpu}</td>
<td>${vm.memory}</td>
<td>${vm.disk}</td>
<td>${vm.cpu_usage}</td>
<td>${vm.mem_usage}</td>
`;
        tr.onclick=function(){
            document.querySelectorAll(".vm-table tr").forEach(x=>x.classList.remove("selected"));
            tr.classList.add("selected");
        };
        tr.oncontextmenu=function(e){
            e.preventDefault();
            tr.click();
            showMenu(e,vm);
        };
        body.appendChild(tr);
    });
}
function showMenu(e,vm){
    let menu=document.getElementById("vm-menu");
    menu.innerHTML="";
    let items=[];
    if(vm.running){
        items=[["开机",null],["关机","poweroff"],["强制停止","reset"],["重启","reboot"],["控制台","console"],["删除",null]];
    }else{
        items=[["开机","poweron"],["关机",null],["强制停止",null],["重启",null],["控制台",null],["删除","delete"]];
    }
    items.forEach(item=>{
        let div=document.createElement("div");
        div.innerText=item[0];
        if(item[1]){
            div.onclick=function(){
                vmAction(item[1], vm);
                hideMenu();
            };
        }
        menu.appendChild(div);
    });
    menu.style.left=e.clientX+"px";
    menu.style.top=e.clientY+"px";
    menu.style.display="block";
}
document.onclick=function(e){
    let menu=document.getElementById("vm-menu");
    if(!menu.contains(e.target)){hideMenu();}
}
function hideMenu(){
    document.getElementById("vm-menu").style.display="none";
}
function vmAction(action,vm){
    window.vmActionCallback(action,vm.id,vm.name);
}
function refreshVM(){alert("刷新");}
function createVM(){alert("创建虚拟机");}
loadVM();
""" % json.dumps(vm_data,ensure_ascii=False)
ui.add_body_html(f"""<script>{js}</script>""")
# ============================
# JS -> Python事件
# ============================
ui.run_javascript(
    """
    window.vmActionCallback=function(action,id,name){
        window.dispatchEvent(
            new CustomEvent("vm-action",{detail:{action:action,id:id,name:name}})
        );
    }
    """
)

@ui.on("vm-action")
def vm_action(e):
    print(
        "收到:",
        e.args
    )
    ui.notify(
        f"{e.args['name']} : {e.args['action']}"
    )
# ============================
# 启动
# ============================
ui.run(
    title="pVirt VM Manager",
    host="0.0.0.0",
    port=5280
)