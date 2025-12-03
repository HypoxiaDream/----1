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
    
    return app
