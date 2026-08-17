import wmi

c = wmi.WMI()

for nic in c.Win32_NetworkAdapter():
    if nic.PhysicalAdapter:
        print(
            nic.Name,
            nic.NetConnectionID
        )
    # else:
    #     print(
    #         nic.Name,
    #         nic.NetConnectionID
    #     )
for nic in c.Win32_NetworkAdapter():
    if nic.NetConnectionID:
        print(
            nic.NetConnectionID,
            nic.NetConnectionStatus
        )

# for nic in c.Win32_NetworkAdapter():
#     if nic.Name == "Microsoft Hyper-V Network Adapter #2":
#
#         nic.NetConnectionID = "wan0"
#         nic.put()
#
#         print("rename ok")
#
# for cfg in c.Win32_NetworkAdapterConfiguration(
#     IPEnabled=True
# ):
#     print(cfg.Description)
#
#     print(cfg.IPAddress)
#     print(cfg.MACAddress)
#
# for nic in c.Win32_NetworkAdapter():
#     print(
#         nic.NetConnectionID,
#         nic.Name
#     )
#
# import subprocess

# out = subprocess.check_output(
#     [
#         "powershell",
#         "-Command",
#         "Get-NetAdapterBinding -ComponentID vms_pp"
#     ],
#     text=True
# )
#
# print(out)

