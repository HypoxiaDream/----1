# 项目设置自动化脚本
import os
import sys
import subprocess
import venv

def create_virtual_environment(venv_dir="venv"):
    """创建虚拟环境"""
    if os.path.exists(venv_dir):
        print(f"✅ 虚拟环境 '{venv_dir}' 已存在")
        return True
    
    try:
        print(f"正在创建虚拟环境到 '{venv_dir}' 目录...")
        venv.create(venv_dir, with_pip=True)
        print("✅ 虚拟环境创建成功！")
        return True
    except Exception as e:
        print(f"❌ 创建虚拟环境失败: {e}")
        return False

def get_python_executable(venv_dir="venv"):
    """获取虚拟环境中的Python可执行文件路径"""
    if sys.platform == "win32":
        return os.path.join(venv_dir, "Scripts", "python.exe")
    else:
        return os.path.join(venv_dir, "bin", "python")

def get_pip_executable(venv_dir="venv"):
    """获取虚拟环境中的pip可执行文件路径"""
    if sys.platform == "win32":
        return os.path.join(venv_dir, "Scripts", "pip.exe")
    else:
        return os.path.join(venv_dir, "bin", "pip")

def install_dependencies(venv_dir="venv", requirements_file="project/requirements/base.txt"):
    """安装项目依赖"""
    pip_exe = get_pip_executable(venv_dir)
    
    if not os.path.exists(pip_exe):
        print(f"❌ 找不到pip可执行文件: {pip_exe}")
        return False
    
    if not os.path.exists(requirements_file):
        print(f"❌ 找不到依赖文件: {requirements_file}")
        return False
    
    try:
        print(f"正在安装依赖...")
        result = subprocess.run([pip_exe, "install", "-r", requirements_file], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ 依赖安装成功！")
            # 显示已安装的包
            print("\n已安装的包:")
            pip_list = subprocess.run([pip_exe, "list"], capture_output=True, text=True)
            print(pip_list.stdout)
            return True
        else:
            print(f"❌ 依赖安装失败:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"❌ 安装依赖时发生错误: {e}")
        return False

def start_project(venv_dir="venv", project_script="project/run.py"):
    """启动项目"""
    python_exe = get_python_executable(venv_dir)
    
    if not os.path.exists(python_exe):
        print(f"❌ 找不到Python可执行文件: {python_exe}")
        return False
    
    if not os.path.exists(project_script):
        print(f"❌ 找不到项目启动脚本: {project_script}")
        return False
    
    try:
        print(f"\n正在启动项目...")
        print(f"项目将运行在 http://127.0.0.1:5000")
        print("按 Ctrl+C 停止项目")
        
        # 使用subprocess.Popen启动项目，这样可以在后台运行
        process = subprocess.Popen([python_exe, project_script], 
                                 cwd=os.path.dirname(project_script) if os.path.dirname(project_script) else None)
        
        # 等待用户输入来停止项目
        input("\n项目已启动。按 Enter 键停止项目...\n")
        
        # 停止项目
        process.terminate()
        print("✅ 项目已停止")
        return True
    except KeyboardInterrupt:
        process.terminate()
        print("✅ 项目已停止")
        return True
    except Exception as e:
        print(f"❌ 启动项目失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("项目设置自动化脚本")
    print("=" * 50)
    
    # 1. 创建虚拟环境
    if not create_virtual_environment():
        return 1
    
    # 2. 安装依赖
    if not install_dependencies():
        return 1
    
    # 3. 启动项目
    if not start_project():
        return 1
    
    print("\n✅ 项目设置完成！")
    return 0

if __name__ == "__main__":
    sys.exit(main())