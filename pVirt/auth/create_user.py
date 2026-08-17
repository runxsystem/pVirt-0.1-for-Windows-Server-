import bcrypt
from auth.user import load_users, save_users

def create_user(username, password, role="administrator"):
    users=load_users()
    if users:
        if username in users:
            raise Exception("User already exists")
    else:
        users = {}
        print("Users not exists")

    password_hash=bcrypt.hashpw(password.encode(), bcrypt.gensalt(12))
    users[username]={
        "password": password_hash.decode(),
        "role": role,
        "enabled": True
    }

    save_users(users)
    return True

if __name__=="__main__":
    if create_user("admin", "admin"):
        print( "create success")