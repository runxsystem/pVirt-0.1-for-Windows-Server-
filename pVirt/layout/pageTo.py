from nicegui.elements.column import Column
import re

# pages:
from pages.api import qemu_action
from pages.dashboard import dashboard
from pages.management import management
from pages.storage import storage, datastore, browser_page, device
from pages.network import network, qemuNetwork, virtboxNetwork
from pages.guest import virtual, qemuvm, virtbox

from pages.host import host

PAGE_MAPs = {
    '/': host,
    '/dashboard': dashboard,
    '/host': host,
    '/management': management,
    '/vm': virtual,
    '/vm/qemu': qemuvm,
    '/vm/qemu/action': qemu_action,
    '/vm/virtbox': virtbox,
    '/storage': storage,
    '/storage/datastore': datastore,
    '/datastore/browser': browser_page,
    '/storage/device': device,
    '/network': network,
    '/network/qemu': qemuNetwork,
    '/network/virtbox': virtboxNetwork
}


def to(target: Column, path: str, string_args: str = None, maps_obj: object = None, anyway: str = None):
    if path in PAGE_MAPs:
        page = PAGE_MAPs.get(path)
        target.clear()
        with target:
            page()
    else:
        match = re.search(r'/storage/datastore/([^/]+)/browser', path)
        if match:
            ds_name = match.group(1)
            page = PAGE_MAPs.get('/datastore/browser')
            target.clear()
            with target:
                page(ds_name, maps_obj)
        else:
            print(f'页面不存在: {path}')

class Maps():
    def __init__(self, target: Column = None):
        self.target = target

    def subto(self, path: str, string_args: str = None, anyway: str = None):
        print('object pageto:', path, string_args)
        to(target=self.target, path=path, string_args=string_args, maps_obj=self, anyway=anyway)

