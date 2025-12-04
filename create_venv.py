# 创建虚拟环境的Python脚本
import venv
import os

def create_virtual_environment():
    """创建虚拟环境"""
    venv_dir = "venv"
    
    if os.path.exists(venv_dir):
        print(f"虚拟环境目录 '{venv_dir}' 已存在")
        return False
    
    try:
        print(f"正在创建虚拟环境到 '{venv_dir}' 目录...")
        venv.create(venv_dir, with_pip=True)
        print("✅ 虚拟环境创建成功！")
        
        # 显示虚拟环境结构
        print("\n虚拟环境结构:")
        for root, dirs, files in os.walk(venv_dir):
            level = root.replace(venv_dir, '').count(os.sep)
            indent = ' ' * 2 * level
            print(f"{indent}{os.path.basename(root)}/")
            subindent = ' ' * 2 * (level + 1)
            for file in files[:5]:  # 只显示前5个文件
                print(f"{subindent}{file}")
            if len(files) > 5:
                print(f"{subindent}... 还有 {len(files) - 5} 个文件")
        
        return True
    except Exception as e:
        print(f"❌ 创建虚拟环境失败: {e}")
        return False

if __name__ == "__main__":
    create_virtual_environment()