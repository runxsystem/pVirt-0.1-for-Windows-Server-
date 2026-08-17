

from nicegui import ui, app

from starlette.requests import Request





@app.post('/api/create_vm')
async def create_vm(request: Request):
    data = await request.json()
    # 处理数据...
    print("创建虚拟机参数:", data)
    return {"message": "success"}

@ui.page('/')
def main():
    html_text = '''
    <script>
      // ========== 模拟常量 ==========
      const PHYSICAL_CPU_TOTAL = 16;
      const AVAILABLE_MEMORY_GB = 24;
      const STORAGE_LIST = [
        { label: 'datastore1 (SSD)', free: 500, total: 1000 },
        { label: 'datastore2 (HDD)', free: 300, total: 800 },
      ];
      const ISO_LIST = [
        { label: 'Ubuntu 22.04', path: '/iso/ubuntu-22.04.iso' },
        { label: 'CentOS 9', path: '/iso/centos-9.iso' },
        { label: 'Windows Server 2022', path: '/iso/win2022.iso' },
      ];
      const EXISTING_DISKS = [
        { label: 'disk1.qcow2', path: '/vm/disks/disk1.qcow2', size_gb: 20 },
        { label: 'disk2.raw', path: '/vm/disks/disk2.raw', size_gb: 50 },
      ];
      const NETWORKS = ['VM Network', 'Management Network', 'Storage Network'];

      // ========== 向导核心 ==========
      function createVmWizard(onFinish) {
        let currentStep = 0;
        const steps = [
          { title: '1选择创建类型', icon: '📁' },
          { title: '2选择名称和客户机操作系统', icon: '💻' },
          { title: '3选择存储', icon: '💾' },
          { title: '4自定义设置', icon: '⚙️' },
          { title: '5即将完成', icon: '✅' },
        ];

        const config = {
          create_type: 'custom',
          name: '',
          os_family: 'Windows',
          os_version: 'Windows 10',
          storage: STORAGE_LIST[0].label,
          cpu_sockets: 1,
          cpu_cores: 2,
          memory: 4,
          memory_unit: 'GB',
          disks: [],
          network: NETWORKS[0],
          cdrom: null,
          boot_mode: 'bios',
        };

        let dialog, stepContainer, prevBtn, nextBtn, finishBtn;
        let diskContainer; // 用于步骤4动态添加磁盘

        // ---------- 创建对话框 DOM ----------
        function buildDialog() {
          // 主对话框
          dialog = document.createElement('div');
          dialog.className = 'vm-wizard-dialog';
          dialog.innerHTML = `
            <div class="wizard-card">
              <div class="wizard-layout">
                <!-- 左侧步骤列表 -->
                <div class="wizard-sidebar">
                  ${steps.map((s, i) => `
                    <div class="step-item" data-step="${i}">
                      <span class="step-icon">${s.icon}</span>
                      <span class="step-title">${s.title}</span>
                    </div>
                  `).join('')}
                </div>
                <!-- 右侧内容 -->
                <div class="wizard-content">
                  <div class="step-container"></div>
                  <div class="wizard-footer">
                    <button class="btn-cancel">取消</button>
                    <button class="btn-prev">上一页</button>
                    <button class="btn-next">下一页</button>
                    <button class="btn-finish" style="display:none">完成</button>
                  </div>
                </div>
              </div>
            </div>
          `;
          document.body.appendChild(dialog);

          stepContainer = dialog.querySelector('.step-container');
          prevBtn = dialog.querySelector('.btn-prev');
          nextBtn = dialog.querySelector('.btn-next');
          finishBtn = dialog.querySelector('.btn-finish');
          const cancelBtn = dialog.querySelector('.btn-cancel');

          // 事件绑定
          cancelBtn.addEventListener('click', closeDialog);
          prevBtn.addEventListener('click', prevStep);
          nextBtn.addEventListener('click', nextStep);
          finishBtn.addEventListener('click', finish);

          // 覆盖背景点击关闭（可选）
          dialog.addEventListener('click', (e) => {
            if (e.target === dialog) closeDialog();
          });
        }

        // ---------- 步骤渲染 ----------
        function renderStep(stepIdx) {
          stepContainer.innerHTML = '';
          currentStep = stepIdx;
          switch (stepIdx) {
            case 0: renderStep1(); break;
            case 1: renderStep2(); break;
            case 2: renderStep3(); break;
            case 3: renderStep4(); break;
            case 4: renderStep5(); break;
          }
          updateNavigation();
          highlightSidebar();
        }

        function highlightSidebar() {
          dialog.querySelectorAll('.step-item').forEach((item, idx) => {
            item.classList.toggle('active', idx === currentStep);
          });
        }

        function updateNavigation() {
          prevBtn.style.display = currentStep > 0 ? 'inline-block' : 'none';
          const isLast = currentStep === steps.length - 1;
          nextBtn.style.display = isLast ? 'none' : 'inline-block';
          finishBtn.style.display = isLast ? 'inline-block' : 'none';
        }

        // 步骤1：创建类型
        function renderStep1() {
          stepContainer.innerHTML = `
            <div class="step-title">选择创建类型</div>
            <div class="form-group">
              <label><input type="radio" name="create_type" value="typical"> 典型</label>
              <label><input type="radio" name="create_type" value="custom" checked> 自定义</label>
            </div>
          `;
          stepContainer.querySelectorAll('input[name="create_type"]').forEach(r => {
            r.addEventListener('change', (e) => config.create_type = e.target.value);
            if (r.checked) config.create_type = r.value;
          });
        }

        // 步骤2：名称和操作系统
        function renderStep2() {
          stepContainer.innerHTML = `
            <div class="step-title">名称和客户机操作系统</div>
            <div class="form-group">
              <label>虚拟机名称</label>
              <input type="text" class="input-field" id="vm-name" value="${config.name}">
            </div>
            <div class="form-group row">
              <label>客户机操作系统</label>
              <select id="os-family" class="input-field" style="width:120px">
                <option>Windows</option><option>Linux</option><option>Other</option>
              </select>
              <select id="os-version" class="input-field" style="width:160px">
                <option>Windows 10</option><option>Windows Server 2019</option>
                <option>Ubuntu 20.04</option><option>CentOS 8</option>
              </select>
            </div>
          `;
          document.getElementById('vm-name').addEventListener('input', e => config.name = e.target.value);
          document.getElementById('os-family').value = config.os_family;
          document.getElementById('os-version').value = config.os_version;
          document.getElementById('os-family').addEventListener('change', e => config.os_family = e.target.value);
          document.getElementById('os-version').addEventListener('change', e => config.os_version = e.target.value);
        }

        // 步骤3：存储选择
        function renderStep3() {
          const options = STORAGE_LIST.map(s =>
            `<label><input type="radio" name="storage" value="${s.label}" ${s.label === config.storage ? 'checked' : ''}> ${s.label}</label>`
          ).join('<br>');
          stepContainer.innerHTML = `
            <div class="step-title">选择存储</div>
            <div class="form-group">${options}</div>
            <div class="storage-info">容量: ${STORAGE_LIST[0].total} GB (剩余 ${STORAGE_LIST[0].free} GB)</div>
          `;
          stepContainer.querySelectorAll('input[name="storage"]').forEach(r => {
            r.addEventListener('change', e => config.storage = e.target.value);
          });
        }

        // 步骤4：自定义设置
        function renderStep4() {
          let html = `
            <div class="step-title">自定义设置</div>
            <!-- CPU -->
            <div class="form-group row">
              <label class="label-fixed">CPU:</label>
              <input type="number" id="cpu-sockets" class="input-num" value="${config.cpu_sockets}" min="1" max="8">
              <span class="sep">×</span>
              <input type="number" id="cpu-cores" class="input-num" value="${config.cpu_cores}" min="1" max="8">
              <span>(总数: <span id="cpu-total">${config.cpu_sockets * config.cpu_cores}</span> / ${PHYSICAL_CPU_TOTAL})</span>
            </div>
            <!-- 内存 -->
            <div class="form-group row">
              <label class="label-fixed">内存:</label>
              <input type="number" id="mem-val" class="input-num" value="${config.memory}" min="1" max="64">
              <select id="mem-unit" class="input-field" style="width:80px">
                <option value="MB">MB</option>
                <option value="GB" selected>GB</option>
              </select>
              <span>(可用 ${AVAILABLE_MEMORY_GB} GB)</span>
            </div>
            <!-- 磁盘管理 -->
            <div class="form-group">
              <label>磁盘:</label>
              <div id="disk-container"></div>
              <button id="add-disk-btn">+ 添加硬盘</button>
            </div>
            <!-- 网络适配器 -->
            <div class="form-group row">
              <label class="label-fixed">网络适配器:</label>
              <select id="net-select" class="input-field">${NETWORKS.map(n => `<option>${n}</option>`).join('')}</select>
            </div>
            <!-- CD/DVD -->
            <div class="form-group row">
              <label class="label-fixed">CD/DVD:</label>
              <select id="iso-select" class="input-field" style="width:180px">
                <option value="">无</option>
                ${ISO_LIST.map(iso => `<option value="${iso.path}">${iso.label}</option>`).join('')}
              </select>
              <label><input type="checkbox" id="host-cd"> 主机设备</label>
            </div>
            <!-- 启动模式 -->
            <div class="form-group row">
              <label class="label-fixed">启动模式:</label>
              <label><input type="radio" name="boot" value="BIOS" checked> BIOS</label>
              <label><input type="radio" name="boot" value="UEFI"> UEFI</label>
            </div>
          `;
          stepContainer.innerHTML = html;

          // 元素引用与事件绑定
          const cpuSockets = document.getElementById('cpu-sockets');
          const cpuCores = document.getElementById('cpu-cores');
          const cpuTotal = document.getElementById('cpu-total');
          function updateCPU() {
            config.cpu_sockets = parseInt(cpuSockets.value) || 1;
            config.cpu_cores = parseInt(cpuCores.value) || 1;
            cpuTotal.textContent = config.cpu_sockets * config.cpu_cores;
          }
          cpuSockets.addEventListener('input', updateCPU);
          cpuCores.addEventListener('input', updateCPU);

          document.getElementById('mem-val').addEventListener('input', e => config.memory = parseInt(e.target.value) || 4);
          document.getElementById('mem-unit').addEventListener('change', e => config.memory_unit = e.target.value);
          document.getElementById('mem-unit').value = config.memory_unit;

          document.getElementById('net-select').value = config.network;
          document.getElementById('net-select').addEventListener('change', e => config.network = e.target.value);

          const isoSelect = document.getElementById('iso-select');
          const hostCheck = document.getElementById('host-cd');
          isoSelect.value = config.cdrom || '';
          hostCheck.checked = config.cdrom === 'host_device';
          isoSelect.addEventListener('change', e => { config.cdrom = e.target.value; hostCheck.checked = false; });
          hostCheck.addEventListener('change', e => {
            config.cdrom = e.target.checked ? 'host_device' : null;
            if (e.target.checked) isoSelect.value = '';
          });

          document.querySelectorAll('input[name="boot"]').forEach(r => {
            if ((r.value === 'BIOS' && config.boot_mode === 'bios') ||
                (r.value === 'UEFI' && config.boot_mode === 'uefi')) r.checked = true;
            r.addEventListener('change', e => config.boot_mode = e.target.value === 'BIOS' ? 'bios' : 'uefi');
          });

          // 磁盘动态条目
          diskContainer = document.getElementById('disk-container');
          document.getElementById('add-disk-btn').addEventListener('click', () => addDiskEntry());
          // 如果已有磁盘（从config.disks），预添加
          config.disks.forEach(disk => addDiskEntry(disk));
        }

        // 动态添加磁盘条目
        function addDiskEntry(existingDisk = null) {
          const entry = document.createElement('div');
          entry.className = 'disk-entry';
          entry.innerHTML = `
            <select class="disk-mode">
              <option value="virtio">virtio</option>
              <option value="virtscsi">virtscsi</option>
              <option value="ide">ide</option>
            </select>
            <input type="number" class="disk-size" value="${existingDisk ? existingDisk.size_gb : 10}" min="1" max="1000">
            <span>GB</span>
            <label><input type="checkbox" class="disk-existing-check"> 现有磁盘</label>
            <select class="disk-existing-select" style="display:none">
              ${EXISTING_DISKS.map(d => `<option value="${d.path}">${d.label}</option>`).join('')}
            </select>
            <button class="disk-remove">🗑</button>
          `;
          diskContainer.appendChild(entry);

          const modeSelect = entry.querySelector('.disk-mode');
          const sizeInput = entry.querySelector('.disk-size');
          const existCheck = entry.querySelector('.disk-existing-check');
          const existSelect = entry.querySelector('.disk-existing-select');
          const removeBtn = entry.querySelector('.disk-remove');

          // 数据对象关联到条目
          const diskData = existingDisk || { mode: 'virtio', size_gb: 10, existing: null };

          modeSelect.value = diskData.mode;
          sizeInput.value = diskData.size_gb;
          if (diskData.existing) {
            existCheck.checked = true;
            existSelect.style.display = 'inline-block';
            existSelect.value = diskData.existing;
          }

          const updateDisk = () => {
            diskData.mode = modeSelect.value;
            diskData.size_gb = parseInt(sizeInput.value) || 10;
            diskData.existing = existCheck.checked ? existSelect.value : null;
            // 如果选择了现有磁盘，自动填充大小
            if (diskData.existing) {
              const found = EXISTING_DISKS.find(d => d.path === diskData.existing);
              if (found) {
                diskData.size_gb = found.size_gb;
                sizeInput.value = diskData.size_gb;
              }
            }
            syncDisksToConfig();
          };

          modeSelect.addEventListener('change', updateDisk);
          sizeInput.addEventListener('input', updateDisk);
          existCheck.addEventListener('change', () => {
            existSelect.style.display = existCheck.checked ? 'inline-block' : 'none';
            if (!existCheck.checked) diskData.existing = null;
            updateDisk();
          });
          existSelect.addEventListener('change', updateDisk);
          removeBtn.addEventListener('click', () => {
            diskContainer.removeChild(entry);
            syncDisksToConfig();
          });

          syncDisksToConfig();
        }

        function syncDisksToConfig() {
          config.disks = [];
          diskContainer.querySelectorAll('.disk-entry').forEach(entry => {
            const mode = entry.querySelector('.disk-mode').value;
            const size = parseInt(entry.querySelector('.disk-size').value) || 10;
            const existCheck = entry.querySelector('.disk-existing-check');
            const existSelect = entry.querySelector('.disk-existing-select');
            const existing = existCheck.checked ? existSelect.value : null;
            config.disks.push({ mode, size_gb: size, existing });
          });
        }

        // 步骤5：摘要
        function renderStep5() {
          const diskSummary = config.disks.length
            ? config.disks.map((d, i) => `磁盘${i+1}: ${d.mode} ${d.size_gb}GB${d.existing ? ' (现有)' : ''}`).join('<br>')
            : '无';
          stepContainer.innerHTML = `
            <div class="step-title">即将完成</div>
            <div class="summary">
              <div>虚拟机名称: ${config.name || '未命名'}</div>
              <div>操作系统: ${config.os_family} ${config.os_version}</div>
              <div>存储: ${config.storage}</div>
              <div>CPU: ${config.cpu_sockets} 槽位 × ${config.cpu_cores} 核心 = ${config.cpu_sockets * config.cpu_cores} 线程</div>
              <div>内存: ${config.memory} ${config.memory_unit}</div>
              <div>网络适配器: ${config.network}</div>
              <div>CD/DVD: ${config.cdrom || '无'}</div>
              <div>启动模式: ${config.boot_mode.toUpperCase()}</div>
              <div>磁盘: ${diskSummary}</div>
            </div>
          `;
        }

        // ---------- 导航函数 ----------
        function prevStep() {
          if (currentStep > 0) renderStep(currentStep - 1);
        }

        function nextStep() {
          if (currentStep < steps.length - 1) {
            // 简单验证
            if (currentStep === 1 && !config.name) {
              alert('请输入虚拟机名称');
              return;
            }
            if (currentStep === 2 && !config.storage) {
              alert('请选择存储');
              return;
            }
            renderStep(currentStep + 1);
          }
        }

        function finish() {
          const params = { ...config };
          closeDialog();
          if (typeof onFinish === 'function') {
            onFinish(params);
          } else {
            console.log('提交参数:', params);
            // 此处可添加 fetch 请求提交到后端
          }
        }

        function closeDialog() {
          if (dialog) {
            dialog.remove();
            dialog = null;
          }
        }

        // 暴露打开方法
        function open() {
          if (dialog) closeDialog();
          buildDialog();
          renderStep(0);
        }

        return open;
      }

      // 全局挂载，方便调用
      window.openVmWizard = createVmWizard;
    </script>

    <style>
      /* 内联基础样式（可选，可根据需要调整） */
      .vm-wizard-dialog {
        position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
        background: rgba(0,0,0,0.5); display: flex; justify-content: center; align-items: center;
        z-index: 9999;
      }
      .wizard-card {
        background: #1e293b; color: #e2e8f0; border-radius: 8px; width: 800px;
        max-height: 70vh; display: flex; overflow: hidden;
      }
      .wizard-layout { display: flex; flex: 1; }
      .wizard-sidebar {
        width: 200px; background: #0f172a; padding: 16px 8px; display: flex;
        flex-direction: column; gap: 8px;
      }
      .step-item {
        display: flex; align-items: center; gap: 8px; padding: 8px;
        border-radius: 4px; cursor: default;
      }
      .step-item.active { background: #3b82f6; color: white; }
      .step-icon { font-size: 18px; }
      .step-title { font-size: 14px; }
      .wizard-content {
        flex: 1; padding: 16px; display: flex; flex-direction: column;
        overflow-y: auto;
      }
      .step-container { flex: 1; }
      .wizard-footer {
        display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px;
      }
      .wizard-footer button {
        padding: 6px 16px; border: none; border-radius: 4px; cursor: pointer;
      }
      .btn-cancel { background: transparent; color: #94a3b8; }
      .btn-prev { background: transparent; color: #94a3b8; }
      .btn-next { background: #3b82f6; color: white; }
      .btn-finish { background: #22c55e; color: white; }
      .form-group { margin-bottom: 12px; }
      .form-group.row { display: flex; align-items: center; gap: 8px; }
      .input-field { background: #334155; border: 1px solid #475569; color: white; padding: 4px 8px; border-radius: 4px; }
      .input-num { width: 60px; }
      .label-fixed { width: 100px; font-weight: bold; }
      .disk-entry { display: flex; align-items: center; gap: 6px; margin-top: 6px; }
      .summary div { margin: 4px 0; }
    </style>
    '''

    # 再注入向导的 JS 和 CSS
    ui.add_head_html(html_text)

    # 提前注入全局函数定义
    ui.add_head_html('''
    <script>
        // 这个函数必须在 openVmWizard 被调用之前就存在
        function onFinishFromPython(params) {
            console.log("onFinishFromPython");
            fetch('/api/create_vm', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(params)
            }).then(res => {
                if (res.ok) alert("创建成功");
                else alert("失败");
            });
        }
    </script>
    ''')

    ui.button('创建虚拟机', on_click=lambda: ui.run_javascript(
        'window.openVmWizard(onFinishFromPython)'
    ))

ui.run()