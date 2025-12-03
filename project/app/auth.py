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
        
        # 查询用户
        user = User.query.filter_by(username=username).first()
        
        # 验证用户和密码
        if user is None or not user.check_password(password):
            flash('用户名或密码错误', 'danger')
            return redirect(url_for('auth.login'))
        
        # 登录用户
        login_user(user)
        flash('登录成功', 'success')
        
        # 重定向到首页
        return redirect(url_for('main.index'))
    
    # GET 请求，返回登录页面
    return render_template('login.html')

@auth.route('/logout')
@login_required
def logout():
    """退出登录"""
    logout_user()
    flash('已退出登录', 'info')
    return redirect(url_for('auth.login'))
