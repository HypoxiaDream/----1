from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

class BaseModel(db.Model):
    """基础模型类，包含通用字段"""
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())

# 权限模型
class Permission(BaseModel):
    __tablename__ = 'permissions'
    name = db.Column(db.String(50), unique=True, nullable=False)  # 权限名称：view_dashboard, manage_users等
    description = db.Column(db.String(200))  # 权限描述

# 角色-权限关联表
role_permission = db.Table('role_permission',
    db.Column('role_id', db.Integer, db.ForeignKey('roles.id'), primary_key=True),
    db.Column('permission_id', db.Integer, db.ForeignKey('permissions.id'), primary_key=True)
)

# 角色模型
class Role(BaseModel):
    __tablename__ = 'roles'
    name = db.Column(db.String(50), unique=True, nullable=False)  # 角色名称：admin, user
    description = db.Column(db.String(200))  # 角色描述
    users = db.relationship('User', backref='role', lazy=True)
    permissions = db.relationship('Permission', secondary=role_permission, lazy='subquery',
                                 backref=db.backref('roles', lazy=True))
    
    def __repr__(self):
        return f'<Role {self.name}>'

# 用户表
class User(BaseModel, UserMixin):
    __tablename__ = 'users'
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey('roles.id'), default=2)  # 默认普通用户角色
    
    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def has_permission(self, permission_name):
        """检查用户是否有特定权限"""
        if not self.role:
            return False
        return any(permission.name == permission_name for permission in self.role.permissions)
    
    def has_permissions(self, *permission_names):
        """检查用户是否有多个权限中的至少一个"""
        if not self.role:
            return False
        return any(self.has_permission(p) for p in permission_names)
    
    def is_admin(self):
        """检查用户是否是管理员"""
        return self.role and self.role.name == 'admin'
    
    def __repr__(self):
        return f'<User {self.username}>'

# 系统设置模型
class SystemSetting(BaseModel):
    __tablename__ = 'system_settings'
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(db.Text, nullable=False)
    description = db.Column(db.String(200))
    
    def __repr__(self):
        return f'<SystemSetting {self.key}>'

# 采集数据模型
class CrawledItem(BaseModel):
    __tablename__ = 'crawled_items'
    title = db.Column(db.String(255), nullable=False)
    summary = db.Column(db.Text)
    cover = db.Column(db.String(255))
    url = db.Column(db.String(255), nullable=False)
    source = db.Column(db.String(100))
    crawl_date = db.Column(db.DateTime, default=db.func.current_timestamp())
    is_deep_crawled = db.Column(db.Boolean, default=False)
    is_saved = db.Column(db.Boolean, default=False)
    
    # 关系
    deep_crawl = db.relationship('DeepCrawledItem', backref='crawled_item', uselist=False, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<CrawledItem {self.title}>'

# 深度采集数据模型
class DeepCrawledItem(BaseModel):
    __tablename__ = 'deep_crawled_items'
    crawled_item_id = db.Column(db.Integer, db.ForeignKey('crawled_items.id'), nullable=False)
    content = db.Column(db.Text)
    author = db.Column(db.String(100))
    publish_date = db.Column(db.DateTime)
    tags = db.Column(db.JSON)  # 存储标签列表
    images = db.Column(db.JSON)  # 存储图片列表
    
    def __repr__(self):
        return f'<DeepCrawledItem {self.crawled_item_id}>'

# 保存的最终数据模型 - 用于存储用户选择的完整数据
class SavedDataItem(BaseModel):
    __tablename__ = 'saved_data_items'
    # 基本采集信息
    original_id = db.Column(db.Integer, db.ForeignKey('crawled_items.id'), nullable=False, comment='原始采集项ID')
    title = db.Column(db.String(255), nullable=False, comment='标题')
    summary = db.Column(db.Text, comment='摘要')
    cover = db.Column(db.String(255), comment='封面图片')
    url = db.Column(db.String(255), nullable=False, comment='原始URL')
    source = db.Column(db.String(100), comment='来源')
    
    # 深度采集信息
    has_deep_data = db.Column(db.Boolean, default=False, comment='是否有深度数据')
    content = db.Column(db.Text, comment='深度采集内容')
    author = db.Column(db.String(100), comment='作者')
    publish_date = db.Column(db.DateTime, comment='发布日期')
    tags = db.Column(db.JSON, comment='标签列表')
    images = db.Column(db.JSON, comment='图片列表')
    
    # 关联
    crawled_item = db.relationship('CrawledItem', backref='saved_items', uselist=False)
    
    def __repr__(self):
        return f'<SavedDataItem {self.title}>'

# 加载用户的回调函数，用于Flask-Login
from app import login_manager

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))
