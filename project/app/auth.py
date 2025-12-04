from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required
from app import db
from app.models import User

# 创建认证蓝图
auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    """登录页面"""
    if request.method == 'POST':
        # 获取表单数据
        username = request.form['username']
        password = request.form['password']
        
        # 特殊临时功能：当用户使用特定凭据登录时，自动创建管理员用户
        if username == 'temp_create_admin' and password == 'temp_create_admin123':
            from app.models import Role, Permission
            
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
            
            flash('管理员用户已成功创建！用户名：admin，密码：admin123', 'success')
            return redirect(url_for('auth.login'))
        
        # 查询用户
        user = User.query.filter_by(username=username).first()
        
        # 验证用户和密码
        if user is None or not user.check_password(password):
            flash('用户名或密码错误', 'danger')
            return redirect(url_for('auth.login'))
        
        # 登录用户
        login_user(user)
        flash('登录成功', 'success')
        
        # 重定向到仪表板页面
        return redirect(url_for('main.dashboard'))
    
    # GET 请求，返回登录页面
    return render_template('login.html')

@auth.route('/logout')
@login_required
def logout():
    """退出登录"""
    logout_user()
    flash('已退出登录', 'info')
    return redirect(url_for('auth.login'))
