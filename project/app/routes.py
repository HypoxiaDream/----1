from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, logout_user
from app.models import SystemSetting, db

# 创建蓝图
bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """首页路由，重定向到登录页面"""
    return redirect(url_for('auth.login'))

@bp.route('/logout')
@login_required
def logout():
    """退出登录"""
    logout_user()
    return redirect(url_for('auth.login'))

@bp.route('/dashboard')
@login_required
def dashboard():
    """数据报表页面"""
    return render_template('dashboard.html')

@bp.route('/reports')
@login_required
def reports():
    """最新报告页面"""
    return render_template('reports.html')
