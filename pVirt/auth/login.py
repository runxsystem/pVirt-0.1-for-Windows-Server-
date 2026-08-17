from nicegui import ui, context

from auth.user import verify_user, get_role
from auth.session import create_session

def login_page():
    ui.add_head_html('''
    <style>
        body {
            background-image: url('/static/image/bg_globe_01.jpg');
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            margin: 0;
            padding: 0;
            height: 100%;
        }
        .q-btn {
            text-transform: none !important;
        }
    </style>
    ''')
    with ui.column().classes("absolute-center"):
        with ui.card().classes("w-96"):
            ui.label("pVirt").classes("text-h5 text-orange")
            username = ui.input("用户/Username").props('backgrand=white')
            password = ui.input("密码/Password", password=True).props('backgrand=white')
            msg = ui.label()

            def do_login():
                if verify_user(username.value, password.value):
                    msg.text = "Login successed."
                    role = get_role(username.value)
                    request = context.client.request
                    create_session(username.value, request.session["id"], role)
                    # sid = create_session(username.value, request.session["id"], role)
                    # print("username:", username, "session:", sid)
                    # 登录成功后，更新 user 存储
                    # app.storage.user.update({
                    #     'authenticated': True,
                    #     'username': username.value,
                    #     # ... 你可以存储任何其他用户信息
                    #     "session_id": sid
                    # })
                    ui.navigate.to("/")
                else:
                    msg.text="Login failed."
            ui.button("🔐/登录/Login", on_click=do_login).props('color=white').classes("text-orange")