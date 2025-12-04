import sqlite3
import hashlib
import os

# 获取项目根目录
project_root = os.path.abspath(os.path.dirname(__file__))

# 数据库路径
db_path = os.path.join(project_root, 'instance', 'data.db')

# 密码哈希函数
def hash_password(password):
    # 使用与User.set_password相同的哈希算法
    salt = os.urandom(32)
    key = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return salt + key

# 修改admin密码为admin123
def reset_admin_password():
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 生成密码哈希
        hashed_password = hash_password('admin123')
        
        # 更新admin用户的密码
        cursor.execute("UPDATE user SET password = ? WHERE username = ?", (hashed_password, 'admin'))
        
        # 提交更改
        conn.commit()
        
        # 检查是否成功
        if cursor.rowcount > 0:
            print("✓ admin用户密码已成功重置为admin123")
        else:
            print("⚠️ 未找到admin用户，请先创建管理员用户")
            
    except sqlite3.Error as e:
        print(f"❌ 数据库操作错误: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    reset_admin_password()
