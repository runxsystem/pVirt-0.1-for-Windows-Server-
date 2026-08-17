from nicegui import app, context
from auth.session import get_session, session_lang

LANG = {
    "zh": {
        "navigator": "导航器",
        "management": "系统管理",
        "dashboard": "仪表盘",
        "vm": "虚拟机",
        "storage": "存储",
        "datastore": "数据存储",
        "network": "网络",
        "settings": "设置",
        "logout": "退出登录",
        "language": "语言",
        "sampledata": "演示数据",
        "poweron": "开机",
        "poweroff": "关机",
        "destroy": "强制停止",
        "reset": "重启",
        "console": "控制台",
        "delete": "删除",
    },
    "en": {
        "navigator": "Navigator",
        "management": "Management",
        "dashboard": "Dashboard",
        "vm": "Virtual Machines",
        "storage": "Storage",
        "datastore": "DataStore",
        "network": "Network",
        "settings": "Settings",
        "logout": "Logout",
        "language": "Language",
        "sampledata": "Sample Data",
        "poweron": "PowerOn",
        "poweroff": "PowerOff",
        "destroy": "Destroy",
        "reset": "Reset",
        "console": "Console",
        "delete": "Delete",
    }
}

def get_language():
    sid = context.client.request.session["id"]
    lang = get_session(sid)["language"]
    return lang

def set_language(lang):
    sid = context.client.request.session["id"]
    session_lang(sid, lang)
    # app.storage.user["lang"] = lang

def t(key):
    lang = get_language()
    return LANG.get(lang, {}).get(key, key)
