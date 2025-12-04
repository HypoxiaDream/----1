from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from dotenv import load_dotenv
import os

# 加载环境变量
load_dotenv()

# 创建数据库实例
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'  # 设置登录视图

def create_app():
    """创建和配置Flask应用实例"""
    # 显式指定模板和静态目录路径
    import os
    template_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'templates'))
    static_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'static'))
    app = Flask(__name__, template_folder=template_dir, static_folder=static_dir)
    
    # 配置应用
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL') or 'sqlite:///app.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    # 导入并注册蓝图
    from . import routes, auth, admin
    app.register_blueprint(routes.bp)
    app.register_blueprint(auth.auth, url_prefix='/auth')
    app.register_blueprint(admin.admin, url_prefix='/admin')
    
    # 导入模型，确保表被创建
    from . import models
    
    # 创建数据库表（如果不存在）
    with app.app_context():
        db.create_all()
        
        # 自动创建管理员用户（如果不存在）
        from .models import User, Role, Permission
        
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
            print('管理员用户已创建：用户名admin，密码admin123')
    
    return app
