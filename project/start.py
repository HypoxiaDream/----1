from app import create_app, db
from app.models import User, Role

app = create_app()

# 初始化数据库
with app.app_context():
    # 创建所有表
    db.create_all()
    
    print("数据库表创建成功！")
    
    # 创建默认角色
    user_role = Role.query.filter_by(name='用户').first()
    if not user_role:
        user_role = Role(name='用户')
        db.session.add(user_role)
    
    admin_role = Role.query.filter_by(name='admin').first()
    if not admin_role:
        admin_role = Role(name='admin')
        db.session.add(admin_role)
    
    # 创建默认管理员用户
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(username='admin', email='admin@example.com')
        admin_user.set_password('admin123')
        admin_user.role_id = admin_role.id
        db.session.add(admin_user)
        print("默认管理员用户创建成功！")
        print("用户名: admin")
        print("密码: admin123")
    
    # 提交所有更改
    db.session.commit()
    
    print("数据库初始化完成！")

app.run(debug=True)