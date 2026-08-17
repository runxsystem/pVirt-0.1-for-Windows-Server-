from nicegui import ui, app, context
from fastapi import Request
from fastapi.responses import JSONResponse
# from fastapi import Body
from auth.middleware import require_api
from auth.session import get_session
from i18n.lang import t
from config import HOSTNAME
from bin import qemu_utils, pVirt_emu
import random, json
import threading
import multiprocessing

# API：获取数据
def qemu_vms(request: Request):  # 直接注入 request
    return qemu_utils.find_vms()

def threading_run(fun, path):
    t = threading.Thread(target=fun, args=(path,), daemon=True)
    t.start()
# API：执行操作
def qemu_action(request: dict):
    print('API qemu_action:', request)
    vm_name = request.get('qemu')['name']
    action = request.get('action')

    # for vm in qemu_utils.find_qemu_process():
    #     if vm_name in vm['cmdline']:
    #         return {'status': 'ok'}
    for yfpath in qemu_utils.find_qqmu_yaml():
        vm_yaml = f'\\{vm_name}\\{vm_name}.yaml'
        if yfpath.endswith(vm_yaml):
            if action == 'poweron':
                q = pVirt_emu.pVirt()
                threading_run(fun=q.boot_function, path=yfpath)
                # await q.boot_function(yfpath)
                # p = multiprocessing.Process(target=q.boot_function, args=(yfpath, ))
                # p.start()
                del q
            elif action == 'poweroff':
                q = pVirt_emu.pVirt()
                threading_run(fun=q.poweroff_function, path=yfpath)
                del q
            elif action == 'reset':
                q = pVirt_emu.pVirt()
                threading_run(fun=q.reset_function, path=yfpath)
                del q
            elif action == 'destroy':
                # print('destroy')
                q = pVirt_emu.pVirt()
                threading_run(fun=q.destroy_function, path=yfpath)
                # await q.destroy_function(yfpath)
                # t.start()
                del q
            elif action == 'delete':
                q = pVirt_emu.pVirt()
                threading_run(fun=q.delete_function, path=yfpath)
                del q
            elif action == 'console':
                p = qemu_utils.qemu_process(vm_name=vm_name)
                if p:
                    return p
            elif action == 'kill':
                q = pVirt_emu.pVirt()
                threading_run(fun=q.kill_function, path=yfpath)
                del q
            return {'status': 'ok'}



    # # 查找并修改 vm_data（实际中需持久化）

    # for vm in vm_data:
    #     if vm['id'] == vm_id:
    #         if action == 'poweron':
    #             vm['running'] = True
    #             vm['status'] = '运行中'
    #         elif action == 'poweroff':
    #             vm['running'] = False
    #             vm['status'] = '已停止'
    #         # ... 其他操作
    #         break
    return {'status': 'ok'}

