from nicegui import ui
import json


# =========================
# 模拟数据
# =========================

vm_data = [
    {
        "id":100,
        "name":"web-server",
        "type":"KVM",
        "running":True,
        "cpu":4,
        "memory":"8G",
        "disk":"100G",
        "cpu_usage":"23%",
        "mem_usage":"35%"
    },
    {
        "id":101,
        "name":"database",
        "type":"KVM",
        "running":False,
        "cpu":8,
        "memory":"16G",
        "disk":"500G",
        "cpu_usage":"0%",
        "mem_usage":"0%"
    },
]


selected_id = None



# =========================
# 全局CSS
# =========================

ui.add_head_html(
"""
<style>


/* 全局紧凑风格 */

body {

    font-family:
    "Microsoft YaHei",
    Arial;

    font-size:13px;

}


/* 所有按钮 */

.q-btn {

    min-height:28px !important;

    height:28px !important;

    padding-left:10px !important;

    padding-right:10px !important;

    font-size:13px !important;

}


/* 表格 */

.q-table {

    font-size:13px;

}


/* 表头 */

.q-table thead tr {

    height:30px;

}


.q-table tbody tr {

    height:30px;

}


.q-table td,
.q-table th {

    padding:3px 8px !important;

}


/* 去除默认间距 */

.compact-gap {

    gap:4px !important;

}



/* splitter */

.splitter {

    height:5px;

    background:#d0d0d0;

    cursor:row-resize;

}


.splitter:hover {

    background:#888;

}



/* VM选中 */

.vm-selected {

    background:#dbeafe !important;

}



</style>

"""
)



# =========================
# 右键菜单
# =========================

def context_menu(e, vm):

    menu = ui.menu()


    actions=[]


    if vm["running"]:

        actions += [
            "关机",
            "强制停止",
            "重启"
        ]

    else:

        actions += [
            "开机"
        ]


    actions += [
        "控制台",
        "删除"
    ]


    for a in actions:

        menu.item(
            a,
            lambda x=a:
            ui.notify(
                f"{vm['name']} : {x}"
            )
        )


    menu.open(e)



# =========================
# 表格
# =========================

def create_table():


    columns=[

        {
            "name":"id",
            "label":"ID",
            "field":"id",
            "align":"center"
        },

        {
            "name":"name",
            "label":"名称",
            "field":"name"
        },

        {
            "name":"type",
            "label":"类型",
            "field":"type"
        },

        {
            "name":"running",
            "label":"运行",
            "field":"running"
        },

        {
            "name":"cpu",
            "label":"CPU",
            "field":"cpu"
        },

        {
            "name":"memory",
            "label":"内存",
            "field":"memory"
        },

        {
            "name":"disk",
            "label":"磁盘",
            "field":"disk"
        },


        {
            "name":"cpu_usage",
            "label":"CPU占用",
            "field":"cpu_usage"
        },

        {
            "name":"mem_usage",
            "label":"内存占用",
            "field":"mem_usage"
        },

    ]



    table=ui.table(

        columns=columns,

        rows=vm_data,

        row_key="id"

    )



    table.classes(
        "w-full"
    )


    # 点击事件

    def click(e):

        global selected_id

        selected_id=e.args[1]["id"]

        ui.notify(
            f"选择VM {selected_id}"
        )


    table.on(
        "rowClick",
        click
    )


    table.on(
        "rowContextmenu",
        lambda e:
        context_menu(
            e,
            e.args[1]
        )
    )


    return table




# =========================
# 主布局
# =========================


with ui.column().classes(
    "w-full h-screen p-0 m-0 gap-0"
):


    # ---------------------
    # 上半区
    # ---------------------

    with ui.column().classes(
        """
        w-full
        overflow-auto
        border
        p-1
        """
    ).style(
        "height:50%"
    ) as top:



        # 工具栏

        with ui.row().classes(
            """
            w-full
            items-center
            compact-gap
            """
        ):


            ui.button(
                "创建虚拟机",
                icon="add"
            )


            ui.button(
                "刷新",
                icon="refresh"
            )



        # VM表格

        create_table()



    # ---------------------
    # splitter
    # ---------------------

    divider=ui.element(
        "div"
    ).classes(
        "splitter"
    )



    # ---------------------
    # 下半区
    # ---------------------

    with ui.column().classes(
        """
        w-full
        flex-1
        overflow-auto
        border
        p-2
        """
    ):


        ui.label(
            "节点资源"
        )


        ui.separator()


        ui.label(
"""
CPU:
Memory:
Disk:
Network:
"""
        )





# =========================
# 拖动分割线
# =========================


# ui.run_javascript(
# """
#
# let divider =
# document.querySelector('.splitter');
#
#
# let top =
# divider.previousElementSibling;
#
#
# let drag=false;
#
#
#
# divider.onmousedown=function(){
#
#     drag=true;
#
# }
#
#
#
# document.onmouseup=function(){
#
#     drag=false;
#
# }
#
#
#
# document.onmousemove=function(e){
#
#
#     if(!drag)
#         return;
#
#
#     let h=e.clientY;
#
#
#     if(h<120)
#         h=120;
#
#
#     top.style.height=h+"px";
#
#
# }
#
# """
# )




def init_splitter():

    ui.run_javascript(
    """
    let divider =
    document.querySelector('.splitter');


    let top =
    divider.previousElementSibling;


    let drag=false;


    divider.onmousedown=function(){

        drag=true;

    }


    document.onmouseup=function(){

        drag=false;

    }


    document.onmousemove=function(e){

        if(!drag)
            return;


        let h=e.clientY;


        if(h<120)
            h=120;


        top.style.height=h+"px";

    }

    """
    )


ui.timer(
    0.5,
    init_splitter,
    once=True
)


ui.run(
    title="pVirt",
    host="0.0.0.0",
    port=5580
)