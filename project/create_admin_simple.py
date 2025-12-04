from app import db
from app.models import User, Role, Permission

# 创建数据库表
db.create_all()

# 创建角色
admin_role = Role(name='管理员')
db.session.add(admin_role)
user_role = Role(name='用户')
db.session.add(user_role)
db.session.commit()

# 创建权限
permissions = ['view_content', 'add_content', 'edit_content', 'delete_content', 'manage_users']
for perm in permissions:
    p = Permission(name=perm)
    db.session.add(p)
db.session.commit()

# 为管理员角色分配所有权限
for perm in Permission.query.all():
    admin_role.permissions.append(perm)
db.session.commit()

# 创建管理员用户
admin_user = User(username='admin', email='admin@example.com')
admin_user.set_password('admin123')
admin_user.role_id = admin_role.id
db.session.add(admin_user)
db.session.commit()

print('管理员用户创建成功：用户名admin，密码admin123')