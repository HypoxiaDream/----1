# 简单的项目设置脚本，直接调用Python解释器执行操作
import os
import sys
import subprocess

# 获取当前Python解释器路径
python_exe = sys.executable
print(f"使用Python解释器: {python_exe}")

def run_command(cmd, description):
    """运行命令并显示结果"""
    print(f"\n{description}")
    print("=" * 50)
    
    try:
        result = subprocess.run(cmd, shell=False, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"✅ {description} 成功！")
            if result.stdout:
                print("输出:")
                print(result.stdout)
            return True
        else:
            print(f"❌ {description} 失败！")
            if result.stderr:
                print("错误信息:")
                print(result.stderr)
            if result.stdout:
                print("输出:")
                print(result.stdout)
            return False
    except Exception as e:
        print(f"❌ {description} 发生异常: {e}")
        return False

# 1. 创建虚拟环境
print("\n1. 创建虚拟环境")
venv_cmd = [python_exe, "-m", "venv", "venv"]
if not run_command(venv_cmd, "创建虚拟环境"):
    sys.exit(1)

# 2. 安装依赖
print("\n2. 安装项目依赖")
venv_python = os.path.join("venv", "Scripts", "python.exe") if sys.platform == "win32" else os.path.join("venv", "bin", "python")
requirements_file = os.path.join("project", "requirements", "base.txt")

if not os.path.exists(venv_python):
    print(f"❌ 找不到虚拟环境Python可执行文件: {venv_python}")
    sys.exit(1)

if not os.path.exists(requirements_file):
    print(f"❌ 找不到依赖文件: {requirements_file}")
    sys.exit(1)

pip_install_cmd = [venv_python, "-m", "pip", "install", "-r", requirements_file]
if not run_command(pip_install_cmd, "安装依赖"):
    sys.exit(1)

# 3. 启动项目
print("\n3. 启动项目")
run_py = os.path.join("project", "run.py")
start_cmd = [venv_python, run_py]

print(f"\n正在启动项目...")
print(f"项目将运行在 http://127.0.0.1:5000")
print("按 Ctrl+C 停止项目")
print("=" * 50)

try:
    # 直接启动项目，不捕获输出，让用户可以看到实时输出
    process = subprocess.Popen(start_cmd, cwd=os.path.dirname(run_py))
    process.wait()  # 等待项目退出
    print(f"\n✅ 项目已停止")
except KeyboardInterrupt:
    print(f"\n\n正在停止项目...")
    process.terminate()
    process.wait()
    print(f"✅ 项目已停止")
except Exception as e:
    print(f"\n❌ 启动项目发生异常: {e}")
    sys.exit(1)

print("\n✅ 项目设置和启动完成！")