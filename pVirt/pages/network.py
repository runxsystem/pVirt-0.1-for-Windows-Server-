from nicegui import ui, app, context
from auth.middleware import require_login
from i18n.lang import t
from config import HOSTNAME
from bin import store, store_dialog, file_browser

# @ui.page("/network")
@require_login
def network():
    qemuNetwork()

# @ui.page("/network/qemu")
@require_login
def qemuNetwork():
    def content():
        with ui.card().classes("w-full"):
            ui.label(HOSTNAME + ' - ' + t("network")).classes('text-2xl')
            # ui.label(t("storage")).classes("text-xl")
            # ---- 页面布局 ----
            with ui.column().classes('w-full p-4'):
                # 1. 标题行
                # 2. 子标题 + 分段标签（模拟选项卡）
                with ui.row().classes('items-center w-full mt-2'):
                    # ui.label(t("datastore")).classes('text-lg font-semibold mr-4')
                    # 用按钮组模拟标签页（仅视觉，未实现切换）
                    with ui.row().props('flat dense').classes('gap-0'):
                        ui.link("QEMU" + t('network'), target="/network/qemu").classes("text-[#345369]").style('text-decoration-thickness: 3px;')
                        ui.space().classes("w-5")
                        ui.link('VirtBox' + t('network'), target="/network/virtbox").classes("text-[#345369]")
                        # ui.button('设备', on_click=lambda: ui.notify('设备')).props('flat dense')#.classes('text-black bg-white border-l')
                        # ui.button('永久内存', on_click=lambda: ui.notify('永久内存')).props('flat dense').classes('text-black bg-white border-l rounded-r')
                    # ui.space()
                ui.separator()

        with ui.column().classes('w-full flex-1 overflow-auto p-1'):
            with ui.row().classes('gap-2 mt-4 flex-wrap bg-white'):
                ui.label("pVirt v0.1 版本仅支持 Windows 系统的 Qemu Network Emulation 采用用户模式网络架构（NAT模式 + Guest 互不通信）。").props("flat").classes("w-full text-orange")
                with ui.row().classes('gap-2 mt-4 flex-wrap'):
                    svg = '''<svg width="800" height="280">
                            <!-- 定义箭头标记 -->
                            <defs>
                                <marker id="arrowhead" markerWidth="10" markerHeight="7" refX="10" refY="3.5" orient="auto">
                                    <polygon points="0 0, 10 3.5, 0 7" fill="#333" />
                                </marker>
                                <!-- 阴影效果 -->
                                <filter id="shadow" x="-5%" y="-5%" width="110%" height="110%">
                                    <feDropShadow dx="2" dy="2" stdDeviation="3" flood-opacity="0.3"/>
                                </filter>
                            </defs>
        
                            <!-- 背景 -->
                            <rect width="100%" height="100%" fill="#f0f5f5" rx="16"/>
        
                            <!-- ====== 连线（先画线，再画节点，确保节点覆盖线头） ====== -->
        
                            <!-- guest 到 Firewall/DHCP server -->
                            <line x1="120" y1="50" x2="300" y2="50" stroke="#333" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#line)"/>
                            <line x1="210" y1="50" x2="210" y2="230" stroke="#333" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#line)"/>
                            <!-- Firewall/DHCP server 到 Internet -->
                            <line x1="460" y1="50" x2="580" y2="50" stroke="#333" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#line)"/>
                            <!-- Firewall/DHCP server 到 DNS server -->
                            <line x1="210" y1="140" x2="300" y2="140" stroke="#333" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#line)"/>
                            <!-- Firewall/DHCP server 到 SMB server -->
                            <line x1="210" y1="230" x2="300" y2="230" stroke="#333" stroke-width="2" stroke-dasharray="6,4" marker-end="url(#line)"/>
        
                            <!-- 标注连线上的IP地址 (10.0.2.2) 放在 Firewall 和 Internet 之间 -->
                            <text x="500" y="40" font-family="Arial" font-size="14" font-weight="bold" fill="#555">(SNAT)</text>
        
                            <!-- ====== 节点 ====== -->
        
                            <!-- guest 节点 -->
                            <rect x="20" y="20" width="120" height="60" rx="5" fill="#fff" stroke="#4CAF50" stroke-width="1" filter="url(#shadow)"/>
                            <text x="75" y="45" text-anchor="middle" font-family="Arial" font-size="18" font-weight="bold" fill="#333">guest</text>
                            <text x="75" y="65" text-anchor="middle" font-family="Arial" font-size="14" fill="#666">(10.0.2.15)</text>
        
                            <!-- Firewall/DHCP server 节点 -->
                            <rect x="280" y="20" width="200" height="60" rx="5" fill="#fff" stroke="#FF9800" stroke-width="1" filter="url(#shadow)"/>
                            <text x="380" y="45" text-anchor="middle" font-family="Arial" font-size="16" font-weight="bold" fill="#333">Gateway/Firewall/DHCP</text>
                            <text x="380" y="65" text-anchor="middle" font-family="Arial" font-size="14" fill="#666">(10.0.2.2)</text>
        
                            <!-- Internet 节点 -->
                            <rect x="560" y="20" width="160" height="60" rx="5" fill="#fff" stroke="#2196F3" stroke-width="1" filter="url(#shadow)"/>
                            <text x="640" y="45" text-anchor="middle" font-family="Arial" font-size="18" font-weight="bold" fill="#333">Internet</text>
                            <text x="640" y="65" text-anchor="middle" font-family="Arial" font-size="14" fill="#666">(WAN)</text>  <!-- 也可去掉 -->
        
                            <!-- DNS server 节点 -->
                            <rect x="300" y="110" width="160" height="60" rx="5" fill="#fff" stroke="#9C27B0" stroke-width="1" filter="url(#shadow)"/>
                            <text x="380" y="135" text-anchor="middle" font-family="Arial" font-size="18" font-weight="bold" fill="#333">DNS server</text>
                            <text x="380" y="155" text-anchor="middle" font-family="Arial" font-size="14" fill="#666">(10.0.2.3)</text>
        
                            <!-- SMB server 节点 -->
                            <rect x="300" y="200" width="160" height="60" rx="5" fill="#fff" stroke="#F44336" stroke-width="1" filter="url(#shadow)"/>
                            <text x="380" y="225" text-anchor="middle" font-family="Arial" font-size="18" font-weight="bold" fill="#333">SMB server</text>
                            <text x="380" y="245" text-anchor="middle" font-family="Arial" font-size="14" fill="#666">(10.0.2.4)</text>
                            <!-- 标题（可选） -->
                        </svg>'''
                            # <text x="400" y="40" text-anchor="middle" font-family="Arial" font-size="24" font-weight="bold" fill="#333">网络拓扑图</text>
                    return ui.html(svg)

    content()


# @ui.page("/network/virtbox")
@require_login
def virtboxNetwork():
    def content():
        with ui.card().classes("w-full flex-1 overflow-auto"):
            ui.label(HOSTNAME + ' - ' + t("network")).classes('text-2xl')
            # ui.label(t("storage")).classes("text-xl")
            # ---- 页面布局 ----
            with ui.column().classes('w-full p-4'):
                # 1. 标题行
                # 2. 子标题 + 分段标签（模拟选项卡）
                with ui.row().classes('items-center w-full mt-2'):
                    # ui.label(t("datastore")).classes('text-lg font-semibold mr-4')
                    # 用按钮组模拟标签页（仅视觉，未实现切换）
                    with ui.row().props('flat dense').classes('gap-0'):
                        ui.link('QEMU' + t('network'), target="/network/qemu").classes("text-[#345369]")
                        ui.space().classes("w-5")
                        ui.link('VirtBox' + t('network'), target="/network/virtbox").classes("text-[#345369]").style('text-decoration-thickness: 3px;')
                        # ui.button('设备', on_click=lambda: ui.notify('设备')).props('flat dense')#.classes('text-black bg-white border-l')
                        # ui.button('永久内存', on_click=lambda: ui.notify('永久内存')).props('flat dense').classes('text-black bg-white border-l rounded-r')
                    # ui.space()
                ui.separator()
                    # 右侧可放置其他操作，这里留空

                with ui.row().classes('gap-2 mt-4 flex-wrap'):
                    ui.label("pVirt v0.1 版本仅支持 Windows 系统的 Oracle VirtBox 网络暂未开发。").props("flat").classes("w-full text-orange")

    content()