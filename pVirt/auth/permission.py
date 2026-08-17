from nicegui import  ui
from auth.middleware import get_current_user

def require_role(role):
    def decorator(func):
        def wrapper(*args,**kwargs):
            user=get_current_user()
            if not user:
                return
            if user["role"] != role:
                ui.notify("Permission denied")
                return
            return func(*args, **kwargs)
        return wrapper
    return decorator