import os

import yaml
import bcrypt

from config import USER_FILE

def load_users():
    if not os.path.exists(USER_FILE):
        return {}

    with open(USER_FILE, "r", encoding="utf-8") as f:
        data=yaml.safe_load(f)
    # print(data)
    return data.get("users", {})

def save_users(users):
    data={"users": users}
    with open(USER_FILE, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True)

def verify_user(username, password):
    # print(username, password)
    users=load_users()
    if username not in users:
        return False

    user=users[username]
    if not user["enabled"]:
        return False

    return bcrypt.checkpw(password.encode(), user["password"].encode())

def get_role(username):
    users=load_users()
    return users[username]["role"]