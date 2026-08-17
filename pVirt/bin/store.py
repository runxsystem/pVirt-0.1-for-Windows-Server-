import os
import yaml
import shutil
# from pathlib import Path

from config import DATASTORE_FILE

def first():
    with open(DATASTORE_FILE, "w", encoding="utf-8") as s_obj:
        yaml.dump({"datastore": {}}, s_obj, allow_unicode=True)

def load():
    if not os.path.exists(DATASTORE_FILE):
        first()
        return {}
    with open(DATASTORE_FILE, "r", encoding="utf-8") as f:
        data=yaml.safe_load(f)
    if "datastore" in data:
        return data.get("datastore", {})

def dump(datastore):
    data = {"datastore": datastore}
    with open(DATASTORE_FILE, "w", encoding="utf-8") as f:
        yaml.dump(data, f, allow_unicode=True)

def delete(name):
    data = load()
    if name in data:
        data.pop(name)
    dump(data.copy())


def colume():
    return [
        {'name': 'name', 'label': '名称', 'field': 'name', 'align': 'left'},
        {'name': 'capacity', 'label': '容量', 'field': 'capacity', 'align': 'right'},
        {'name': 'provisioned', 'label': '已置备', 'field': 'provisioned', 'align': 'right'},
        {'name': 'available', 'label': '可用', 'field': 'available', 'align': 'right'},
        {'name': 'storage_type', 'label': '类型', 'field': 'storage_type', 'align': 'left'},
        # {'name': 'type', 'label': '驱动器类型', 'field': 'type', 'align': 'left'},
        # {'name': 'thin', 'label': '精简置备', 'field': 'thin', 'align': 'left'},
        {'name': 'access', 'label': '访问', 'field': 'access', 'align': 'left'},
        {'name': 'path', 'label': '路径', 'field': 'path', 'align': 'left'},
    ]


def create(name, path):
    data = load()
    for n in data.keys():
        if n == name:
            return False
        if path == data[n]["path"]:
            return False
    if os.path.isdir(path):
        data[name] = {"name": name, "path": path, "storage_type": "目录", "access": "读写"}
        dump(data.copy())
        return True
    return False

def get_disk_space(path: str):
    """
    获取指定路径所在磁盘的总容量和剩余容量（字节）
    返回: (total_bytes, free_bytes)
    """
    try:
        usage = shutil.disk_usage(path)
    except:
        return 0, 0
    # print(usage)
    return usage.total, usage.free

def format_size(size_bytes: int) -> str:
    """将字节数转换为合适的单位（B、KB、MB、GB、TB）"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} PB"

def load_info1():
    """
    :return: [{'label': 'name', 'free': int, 'total': int},]
    """
    datastore = load()
    datastore_info = []
    gb_size = 1024 * 1024 * 1024
    for dstor in datastore.values():
        dstor_name = dstor['name']
        dstor_path = dstor['path']
        total, free = get_disk_space(path=dstor_path)
        dstor_total = round(total / gb_size, 3)
        dstor_free = round(free / gb_size, 3)
        datastore_info.append({
            'name': dstor_name,
            'label': dstor_name,
            'free': dstor_free,
            'total': dstor_total
        }.copy())
    return datastore_info

def find_iso():
    iso_list = [{
        'label': None, 'datastore': None, 'name': None, 'path': None, 'file': None
    }]
    dstor = load()
    for dirt in dstor.values():
        ds_name = dirt['name']
        ds_path = dirt['path'] + '\\cdrom-pubs'
        # root = Path(path)
        #iso_files = list(root.rglob("*.iso"))
        for root, dirs, files in os.walk(ds_path):
            for f in files:
                if f.endswith(".iso") or f.endswith(".ISO") or f.endswith(".Iso"):
                    iso_list.append({
                        'label': f,
                        'datastore': ds_name,
                        'name': f.replace(".iso", "").replace(".ISO", "").replace(".Iso", ""),
                        'path': f"{ds_name}:\\cdrom-pubs\\{f}",
                        'file': f"{ds_path}\\{f}",
                    }.copy())
    return iso_list

def test():
    rows = [
        {'name': '192.168.1.198', 'type': 'SSD', 'capacity': '1.74 TB', 'provisioned': '1.74 TB',
         'available': '1.99 GB',
         'storage_type': 'VMF56', 'thin': '受支持', 'access': '单个'},
        {'name': 'datastorage_SATA8TB', 'type': '非 SSD', 'capacity': '7.28 TB', 'provisioned': '1.01 TB',
         'available': '6.27 TB',
         'storage_type': 'VMF56', 'thin': '受支持', 'access': '单个'},
    ]
    data = {}
    for nd in rows:
        name = nd["name"]
        data[name] = nd
    print(data)
    dump(data)



