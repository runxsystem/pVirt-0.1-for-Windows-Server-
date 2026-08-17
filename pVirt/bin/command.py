import subprocess

def run_cmd(command: list, timeout: int = 30) -> tuple[str, str, int]:
    """
    执行命令并返回 (stdout, stderr, returncode)
    :param command: 命令及参数列表，如 ['dir', '/b'] 或 ['ping', '127.0.0.1']
    :param timeout: 超时时间（秒）
    """
    try:
        result = subprocess.run(
            command,
            capture_output=True,      # 捕获 stdout 和 stderr
            text=True,                # 返回字符串而非字节
            shell=False,              # 强烈推荐保持 False（详见下文）
            timeout=timeout,
            check=False               # 不自动抛出异常，自行处理返回码
        )
        return result.stdout, result.stderr, result.returncode
    except subprocess.TimeoutExpired as e:
        return "", f"命令超时（{timeout}秒）", -1
    except FileNotFoundError:
        return "", f"命令未找到: {command[0]}", -1
    except Exception as e:
        return "", f"执行出错: {e}", -1

def popen_cmd(command: list, timeout: int = 30) -> tuple[str, str, int]:
    proc = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=True,
        text=True
    )
    # # 逐行读取 stdout（实时输出）
    # while True:
    #     line = proc.stdout.readline()
    #     if not line:
    #         break
    #     print('>>', line.strip())
    #
    # # 等待进程结束并获取剩余输出
    stdout, stderr = proc.communicate(timeout=timeout)
    return stdout, stderr, proc.returncode



# # 使用示例
# out, err, code = popen_cmd(['ping', '127.0.0.1', '-n', '1'])
# if code == 0:
#     print("成功:", out)
# else:
#     print("失败:", err)