from nicegui import ui, app, context
from auth.session import delete_session, get_session, session_lang
from i18n.lang import t, set_language
from config import HOSTNAME
from layout import menu_fun

# main_layout:

def main_one_layout(content, pagename: str):
    # ---- 1. 从用户存储中读取语言偏好 ----
    sid = context.client.request.session["id"]
    lang = get_session(sid)["language"]
    # print("main_layout->lang:", lang)
    set_language(lang)  # 设置当前请求的语言
    ui.add_head_html('''
    <style>
        /* 重置浏览器默认边距，防止白边 */
        html, body {
            margin: 0 !important;
            padding: 0 !important;
            width: 100%;
            height: 100%;
            overflow: hidden;   /* 禁止页面整体滚动，交给内部滚动 */
        }
        body {
            background-image: url('/static/image/bg_globe_01.jpg');
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            margin: 0;
            padding: 0;
            height: 100%;
        }
        /* 确保 NiceGUI 的主容器也占满 */
        .nicegui-content {
            width: 100% !important;
            height: 100% !important;
        }
        /* 你的其他样式... */
        .q-btn { text-transform: none !important; }
        .q-table tbody tr.selected {
            background-color: #345368 !important;  /* 自定义选中颜色 */
            color: #FFFFFF;
        }
    </style>
    ''')
    # 3. 整体容器：占满视口高度，纵向排列
    with ui.column().classes('w-full h-screen'):
        # with ui.header().classes("bg-[#E8E8E8] text-orange h-14 items-center px-8"):
        with ui.row().classes('w-full flex-shrink-0 bg-[#E8E8E8] h-12 items-center px-8'):
            sid = context.client.request.session["id"]
            session = get_session(session_id=sid)
            username = session["username"]
            #
            ui.label("pVirt").classes("text-xl text-orange")
            # ui.space()
            with ui.row().classes('ml-auto items-center gap-4'):
                ui.select(
                    {"zh": "中文", "en": "English"},
                    value=lang,
                    on_change=lambda e: change_lang(e.value, sid)
                ).props("dense").classes("w-20")
                ui.label("👤" + username + "@" + HOSTNAME).classes("bg-gray-300 text-blue p-2 rounded")
                ui.button(t("logout"), on_click=lambda: logout(sid)).props("flat").classes("text-orange")

        # with ui.row().classes("w-full h-screen fixed top-17 left-0 right-0 z-50"):
        with ui.row().classes("w-full flex-1 overflow-hidden"):
            # 左侧菜单
            menu_data = menu_fun.finder()
            ui_path = ['/dashboard', '/host', '/vm', '/storage', '/network']
            with ui.column().classes("h-full w-56 bg-gray-200 p-2 z-50 overflow-auto"):
                # 构建左侧菜单
                def render_menu_item(item, level=0):
                    print(level, item)
                    children = item.get('children', [])
                    path = item.get('path')
                    active = path == pagename

                    if children:
                        expanded = False if level else True
                        expanded_icon = 'chevron_right' if level else 'expand_more'
                        with ui.column().classes('w-full gap-0'):
                            def select_menu(path: str):
                                ui.navigate.to(path)

                            with ui.row().classes('w-full items-center cursor-pointer hover:bg-gray-300 py-0.5').style(
                                    f'padding-left: {level * 16}px') as row:
                                arrow = ui.icon(expanded_icon, size='16px').classes('mr-1')
                                ui.icon(item.get('icon', 'folder'), size='17px').classes('mr-1')
                                # ui.label(item['label']).classes('text-sm')
                                with ui.item(on_click=lambda p=item['path']: select_menu(p)).classes(
                                        'min-h-0 h-5 p-0 m-0 w-1/2'):
                                    ui.label(item['label']).classes('text-sm leading-5')

                            children_box = ui.column().classes('w-full gap-0')
                            if level == 0:
                                children_box.set_visibility(True)
                            else:
                                children_box.set_visibility(False)

                            def toggle():
                                nonlocal expanded
                                expanded = not expanded
                                children_box.set_visibility(expanded)
                                arrow.name = 'expand_more' if expanded else 'chevron_right'

                            row.on('click', toggle)

                            with children_box:
                                for child in children:
                                    render_menu_item(child, level + 1)
                    else:
                        with ui.row().classes(
                                'w-full items-center cursor-pointer py-0.5 'f'{"bg-[#526674] text-white" if active else "hover:bg-gray-300"}').style(
                                f'padding-left: {level * 16 + 22}px') as row:
                            ui.icon(item.get('icon', 'folder'), size='17px').classes('mr-1')
                            ui.label(item['label']).classes('text-sm')
                            if path:
                                row.on('click', lambda p=path: ui.navigate.to(p))

                def menu():
                    with ui.column().classes('h-screen w-48 bg-gray-200 p-1 gap-0'):
                        ui.label(t('navigator')).classes('text-base font-bold px-2 py-1')
                        with ui.list().classes('w-full').props('dense'):
                            # render_menu(menu_data['children'])
                            render_menu_item(menu_data)
                menu()
            # 右侧内容
            with ui.column().classes("h-full w-full flex-1 p-4 overflow-auto"):
                content()
        with ui.row().classes("h-2 overflow-hidden"):
            # ui.label("pVirt").classes("text-orange")
            pass

def logout(sid):
    # 删除session
    delete_session(session_id=sid)
    ui.navigate.to("/")

def change_lang(lang, sid):
    # print("main_layout.change_lan:", lang)
    session_lang(sid, lang)
    # set_language(lang)
    ui.navigate.reload()


