# 简单功能测试脚本
import sys
import os

# 添加项目路径到Python路径
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# 导入应用和模型
from app import create_app, db
from app.models import User, Role, SystemSetting

print("测试应用功能...")

# 创建应用实例
app = create_app()

# 在应用上下文中进行测试
with app.app_context():
    try:
        # 测试数据库连接
        print("测试数据库连接...")
        db.create_all()
        print("✓ 数据库连接成功")
        
        # 测试角色表
        print("测试角色表...")
        admin_role = Role.query.filter_by(name='admin').first()
        user_role = Role.query.filter_by(name='user').first()
        
        if not admin_role:
            admin_role = Role(name='admin', description='管理员')
            db.session.add(admin_role)
        if not user_role:
            user_role = Role(name='user', description='普通用户')
            db.session.add(user_role)
        db.session.commit()
        print("✓ 角色表测试成功")
        
        # 测试用户表
        print("测试用户表...")
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin_user = User(username='admin', email='admin@example.com', role_id=admin_role.id)
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
        print("✓ 用户表测试成功")
        
        # 测试系统设置表
        print("测试系统设置表...")
        app_name = SystemSetting.query.filter_by(key='app_name').first()
        if not app_name:
            app_name = SystemSetting(key='app_name', value='政企舆情监控平台', description='应用名称')
            db.session.add(app_name)
        db.session.commit()
        print("✓ 系统设置表测试成功")
        
        # 测试登录功能
        print("测试用户登录...")
        if admin_user.check_password('admin123'):
            print("✓ 用户登录成功")
        else:
            print("✗ 用户登录失败")
        
        print("\n所有功能测试完成！应用程序可以正常运行。")
        print("\n请在浏览器中访问 http://localhost:5000 来使用应用程序。")
        print("管理员账号: admin")
        print("管理员密码: admin123")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # 关闭数据库连接
        db.session.remove()
