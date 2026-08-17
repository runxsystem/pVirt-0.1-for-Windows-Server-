from bin import pVirt_emu
from bin import qemu_utils
from pages import api
import re
import websockets



def t1():
    mon = pVirt_emu.Monitor(port=15703)
    x = mon.connect()
    # print(x)
    # if x:
    #     print(mon.execute('help'))
    #     print(mon.execute('help info'))
    #     print(mon.execute('info vnc'))
    #     mon.close()
    # print(mon.netcat('info block'))
    d = mon.execute('info pcie')
    print(d)
    d = mon.execute('info pci')
    print(d)
    d = mon.execute('info qtree')
    print(d)
    d = mon.execute('info vnc')
    print(d)
    d = mon.execute('system_reset')
    print(d)
    d = mon.execute('info vnc')
    print(d)
    mon.close()
    # matches = re.search(
    #     # r'Server:\s+([^:\s]+):(\d+)\s+\(ipv4(?:\s+\(Websocket\))?\)',
    #     r'Server:\s+(?:[^:\s]+:)?(\d+)\s+\(ipv4\)',
    #     d
    # )
    # d = mon.netcat('quit')
    # print(d)
    #
    # print(matches.group(1))



def t2():
    import yaml, json
    with open(r'E:\SVC-DataStore\pVirt-SVC-002\pVirt-SVC-002.yaml', 'r') as f_obj:
        data = yaml.safe_load(f_obj.read())
    print(json.dumps(data, indent=4, ensure_ascii=False))
    d2 = list(data['qemu'].keys())
    d2.sort()
    print(d2)
    x = ['name','boot_mode','architecture','os_family','cpu_sockets','cpu_cores','memory','memory_unit','disks','networks','network_adapter','network_mode','cdrom_file']
    x.sort()
    print(x)

import asyncio
import websockets
def t3():
    print(qemu_utils.find_qemu_process())



    async def connect_to_qemu():
        qemu_ws_url = "ws://127.0.0.1:15700"
        async with websockets.connect(qemu_ws_url, max_size=None) as qemu_ws:
            await qemu_ws.send('{"execute": "qmp_capabilities"}')
            response = await qemu_ws.recv()
            return response


    result = asyncio.run(connect_to_qemu())
    print(result)


    result = asyncio.run(api.qemu_action({}))
    print(result)

def t4():
    print(qemu_utils.find_qemu_process())

# t4()
# t1()

pcieset_2 = [dev for n in range(2, 9) for dev in ('-device', f'pcie-root-port,chassis={n},id=pcie.1.{n},bus=pci.0,addr=0x5.0x{n - 1}')]
pretext = []
for ind in range(len(pcieset_2)// 2):
    pretext_sub = []
    device = pcieset_2[2 * ind]
    infos = pcieset_2[2 * ind + 1]
    match = re.search(r',id=([^,]+)', infos)
    if match:
        devid = match.group(1)
        pretext_sub.append(f'[device "{devid}"]')
        for xargs in infos.split(','):
            if re.match('^(?!id=).+=', xargs):
                pretext_sub.append(re.sub(r'^([^=]+)=(.+)$', r'  \1 = "\2"', xargs))
            elif xargs.count('=') == 0:
                pretext_sub.insert(1, f'  driver = "{xargs}"')
        pretext_sub.append('')
    [pretext.append(x) for x in pretext_sub]

# for t in pretext:
#     print(t)
print("\n".join( pretext))

for ind, di in enumerate(pretext):
    print(ind, di)