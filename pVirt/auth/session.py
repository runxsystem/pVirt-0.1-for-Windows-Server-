import os
import json
import time
import uuid

SESSION_DIR = "sessions"
SESSION_TIMEOUT = 1800   # 0.5小时

session_cache = {}

def create_session(username, session_id, role):
    # session_id = str(uuid.uuid4())
    session = {
        "username": username,
        "role": role,
        "create_time": time.time(),
        "last_access": time.time(),
        "language": "zh"
    }
    # path = os.path.join(SESSION_DIR, session_id + ".json")
    # with open(path, "w") as f:
    #     json.dump(session, f)

    session_cache[session_id] = session
    return session_id

def get_session(session_id):
    if not session_id:
        return None
    # path = os.path.join(SESSION_DIR, session_id + ".json")
    # if not os.path.exists(path):
    #     return None
    # with open(path) as f:
    #     session=json.load(f)
    if session_id not in session_cache.keys():
        return None
    session = session_cache.get(session_id)
    # 超时检查
    if time.time() - session["last_access"] > SESSION_TIMEOUT:
        delete_session(session_id)
        return None

    # 更新时间
    # session["last_access"] = time.time()
    # with open(path,"w") as f:
    #     json.dump(session,f)
    session_cache[session_id]["last_access"] = time.time()
    return session

def delete_session(session_id):
    # path=os.path.join(SESSION_DIR, session_id+".json")
    # if os.path.exists(path):
    #     os.remove(path)
    session_cache.pop(session_id)

def session_lang(session_id, lang):
    session_cache[session_id]["language"] = lang