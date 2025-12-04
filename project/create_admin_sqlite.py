import sqlite3

# 连接到SQLite数据库
conn = sqlite3.connect('instance/database.db')
cursor = conn.cursor()

# 创建角色表（如果不存在）
cursor.execute('''
    CREATE TABLE IF NOT EXISTS role (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL UNIQUE
    )
''')

# 创建权限表（如果不存在）
cursor.execute('''
    CREATE TABLE IF NOT EXISTS permission (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL UNIQUE
    )
''')

# 创建角色权限关联表（如果不存在）
cursor.execute('''
    CREATE TABLE IF NOT EXISTS role_permissions (
        role_id INTEGER,
        permission_id INTEGER,
        PRIMARY KEY (role_id, permission_id),
        FOREIGN KEY (role_id) REFERENCES role(id),
        FOREIGN KEY (permission_id) REFERENCES permission(id)
    )
''')

# 创建用户表（如果不存在）
cursor.execute('''
    CREATE TABLE IF NOT EXISTS user (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username VARCHAR(100) NOT NULL UNIQUE,
        email VARCHAR(100) NOT NULL UNIQUE,
        password_hash VARCHAR(200) NOT NULL,
        role_id INTEGER DEFAULT 2,
        FOREIGN KEY (role_id) REFERENCES role(id)
    )
''')

# 创建角色
cursor.execute('INSERT OR IGNORE INTO role (name) VALUES (?)', ('管理员',))
cursor.execute('INSERT OR IGNORE INTO role (name) VALUES (?)', ('用户',))

# 创建权限
permissions = ['view_content', 'add_content', 'edit_content', 'delete_content', 'manage_users']
for perm in permissions:
    cursor.execute('INSERT OR IGNORE INTO permission (name) VALUES (?)', (perm,))

# 获取管理员角色ID
cursor.execute('SELECT id FROM role WHERE name = ?', ('管理员',))
admin_role_id = cursor.fetchone()[0]

# 获取所有权限ID
cursor.execute('SELECT id FROM permission')
permission_ids = [row[0] for row in cursor.fetchall()]

# 为管理员角色分配所有权限
for perm_id in permission_ids:
    cursor.execute('INSERT OR IGNORE INTO role_permissions (role_id, permission_id) VALUES (?, ?)', (admin_role_id, perm_id))

# 创建管理员用户
# 密码哈希：admin123
admin_password_hash = 'pbkdf2:sha256:60070c049925f3ee305d637364550334bc25d1720251781a978c32a5679b207e$d15b0039e922ca683269438b4b02656d1b1b353923b48a149639c87e652b3710'
cursor.execute('INSERT OR IGNORE INTO user (username, email, password_hash, role_id) VALUES (?, ?, ?, ?)', ('admin', 'admin@example.com', admin_password_hash, admin_role_id))

# 提交更改并关闭连接
conn.commit()
conn.close()

print('管理员用户创建成功！')
print('用户名：admin')
print('密码：admin123')