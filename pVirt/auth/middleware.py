from functools import wraps
from contextvars import ContextVar
from nicegui import ui, context
from auth.session import get_session
# from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi import Request

current_user = ContextVar("current_user", default=None)

# def get_current_user():
#     return current_user.get()

def require_login(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        sid = context.client.request.session["id"]
        session = get_session(sid)

        if not session:
            ui.navigate.to("/")
            # return JSONResponse(status_code=401, content={"detail": "Missing or invalid token"})
            return
        token = current_user.set(session)

        try:
            return func(*args, **kwargs)
        finally:
            current_user.reset(token)
    return wrapper

def require_api(func):
    @wraps(func)
    def wrapper(request: Request, *args, **kwargs):
        sid = request.session.get("id")
        if not sid:
            return JSONResponse(status_code=401, content={"error": "未登录"})
        session = get_session(sid)
        if not session:
            return JSONResponse(status_code=401, content={"error": "会话无效"})
        # 将 session 注入到 kwargs，供视图使用
        # kwargs['current_user'] = session
        return func(request, *args, **kwargs)
    return wrapper
