import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

# 导入必要的模块
from app import db
from app.models import User, Role, Permission

# 初始化数据库
with db.app.app_context():
    db.create_all()
    
    # 创建角色
    admin_role = Role.query.filter_by(name='管理员').first()
    if not admin_role:
        admin_role = Role(name='管理员')
        db.session.add(admin_role)
        db.session.commit()
    
    user_role = Role.query.filter_by(name='用户').first()
    if not user_role:
        user_role = Role(name='用户')
        db.session.add(user_role)
        db.session.commit()
    
    # 创建权限
    permissions = ['view_content', 'add_content', 'edit_content', 'delete_content', 'manage_users']
    for perm_name in permissions:
        perm = Permission.query.filter_by(name=perm_name).first()
        if not perm:
            perm = Permission(name=perm_name)
            db.session.add(perm)
            db.session.commit()
    
    # 为管理员角色分配所有权限
    for perm in Permission.query.all():
        if perm not in admin_role.permissions:
            admin_role.permissions.append(perm)
    db.session.commit()
    
    # 创建管理员用户
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(username='admin', email='admin@example.com')
        admin_user.set_password('admin123')
        admin_user.role_id = admin_role.id
        db.session.add(admin_user)
        db.session.commit()
        print('管理员用户创建成功：用户名admin，密码admin123')
    else:
        print('管理员用户已存在：用户名admin，密码admin123')
    
    # 测试管理员用户是否可以登录
    if admin_user.check_password('admin123'):
        print('管理员用户密码验证成功！')
    else:
        print('管理员用户密码验证失败！')

print('脚本执行完成！')