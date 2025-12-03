from flask import Blueprint, render_template, redirect, url_for, request, jsonify, current_app
from flask_login import login_required, current_user
from app.models import db, User, Role, SystemSetting, Permission
import json
import os
from werkzeug.utils import secure_filename

admin = Blueprint('admin', __name__)

# 权限检查装饰器
def admin_required(f):
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role.name != 'admin':
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@admin.route('/user-management')
@login_required
@admin_required
def user_management():
    return render_template('user_management.html')

@admin.route('/get-users', methods=['GET'])
def get_users():
    # 获取用户数据，支持分页
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    offset = (page - 1) * limit
    
    users = User.query.offset(offset).limit(limit).all()
    total = User.query.count()
    
    # 构建返回数据
    data = []
    for user in users:
        data.append({
            'id': user.id,
            'username': user.username,
            'email': user.email if hasattr(user, 'email') else '',
            'role_name': user.role.name,
            'created_at': user.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': user.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    
    return jsonify({
        'code': 0,
        'msg': '',
        'count': total,
        'data': data
    })

@admin.route('/add-user', methods=['GET', 'POST'])
@login_required
@admin_required
def add_user():
    roles = Role.query.all()
    
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role_id = request.form['role_id']
        email = request.form.get('email', '')
        
        # 检查用户名是否已存在
        if User.query.filter_by(username=username).first():
            return jsonify({'success': False, 'message': '用户名已存在'})
        
        # 创建新用户
        user = User(username=username)
        user.set_password(password)
        user.role_id = role_id
        if email:
            user.email = email
        
        try:
            db.session.add(user)
            db.session.commit()
            return jsonify({'success': True, 'message': '用户添加成功'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'添加失败: {str(e)}'})
    
    return render_template('user_form.html', roles=roles)

@admin.route('/edit-user/<int:user_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    roles = Role.query.all()
    
    if request.method == 'POST':
        username = request.form['username']
        role_id = request.form['role_id']
        email = request.form.get('email', '')
        
        # 检查用户名是否已存在（排除当前用户）
        existing_user = User.query.filter(User.username == username, User.id != user_id).first()
        if existing_user:
            return jsonify({'success': False, 'message': '用户名已存在'})
        
        try:
            user.username = username
            user.role_id = role_id
            if email:
                user.email = email
            
            # 如果提供了新密码，则更新密码
            if 'password' in request.form and request.form['password']:
                user.set_password(request.form['password'])
            
            db.session.commit()
            return jsonify({'success': True, 'message': '用户编辑成功'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'编辑失败: {str(e)}'})
    
    return render_template('user_form.html', user=user, roles=roles)

@admin.route('/delete-user/<int:user_id>', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    # 不能删除自己
    if user_id == current_user.id:
        return jsonify({'success': False, 'message': '不能删除自己'})
    
    user = User.query.get_or_404(user_id)
    
    try:
        db.session.delete(user)
        db.session.commit()
        return jsonify({'success': True, 'message': '用户删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

@admin.route('/role-management')
@login_required
@admin_required
def role_management():
    return render_template('role_management.html')

@admin.route('/get-roles', methods=['GET'])
def get_roles():
    # 获取角色数据，支持分页
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    offset = (page - 1) * limit
    
    roles = Role.query.offset(offset).limit(limit).all()
    total = Role.query.count()
    
    # 构建返回数据
    data = []
    for role in roles:
        data.append({
            'id': role.id,
            'name': role.name,
            'description': role.description,
            'user_count': len(role.users),
            'created_at': role.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': role.updated_at.strftime('%Y-%m-%d %H:%M:%S')
        })
    
    return jsonify({
        'code': 0,
        'msg': '',
        'count': total,
        'data': data
    })

@admin.route('/add-role', methods=['GET', 'POST'])
@login_required
@admin_required
def add_role():
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        
        # 检查角色名称是否已存在
        if Role.query.filter_by(name=name).first():
            return jsonify({'success': False, 'message': '角色名称已存在'})
        
        # 创建新角色
        role = Role(name=name, description=description)
        
        try:
            db.session.add(role)
            db.session.commit()
            return jsonify({'success': True, 'message': '角色添加成功'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'添加失败: {str(e)}'})
    
    return render_template('role_form.html')

@admin.route('/edit-role/<int:role_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_role(role_id):
    role = Role.query.get_or_404(role_id)
    
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        
        # 检查角色名称是否已存在（排除当前角色）
        existing_role = Role.query.filter(Role.name == name, Role.id != role_id).first()
        if existing_role:
            return jsonify({'success': False, 'message': '角色名称已存在'})
        
        try:
            role.name = name
            role.description = description
            db.session.commit()
            return jsonify({'success': True, 'message': '角色编辑成功'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'编辑失败: {str(e)}'})
    
    return render_template('role_form.html', role=role)

@admin.route('/delete-role/<int:role_id>', methods=['POST'])
@login_required
@admin_required
def delete_role(role_id):
    # 不能删除系统默认角色（admin）
    role = Role.query.get_or_404(role_id)
    if role.name == 'admin':
        return jsonify({'success': False, 'message': '不能删除系统默认角色'})
    
    # 检查角色是否有用户使用
    if len(role.users) > 0:
        return jsonify({'success': False, 'message': '该角色正在被用户使用，无法删除'})
    
    try:
        db.session.delete(role)
        db.session.commit()
        return jsonify({'success': True, 'message': '角色删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

# 权限管理路由
@admin.route('/permission-management')
@login_required
def permission_management():
    """权限管理页面"""
    return render_template('permission_management.html')

@admin.route('/get-permissions')
@login_required
def get_permissions():
    """获取权限列表"""
    try:
        page = request.args.get('page', 1, type=int)
        limit = request.args.get('limit', 10, type=int)
        
        permissions = Permission.query.paginate(page=page, per_page=limit, error_out=False)
        data = {
            'code': 0,
            'msg': '',
            'count': permissions.total,
            'data': [{
                'id': permission.id,
                'name': permission.name,
                'description': permission.description,
                'created_at': permission.created_at.strftime('%Y-%m-%d %H:%M:%S')
            } for permission in permissions.items]
        }
        return jsonify(data)
    except Exception as e:
        return jsonify({'code': 1, 'msg': f'获取权限列表失败: {str(e)}'})

@admin.route('/permission-form')
@login_required
def permission_form():
    """添加权限表单页面"""
    return render_template('permission_form.html')

@admin.route('/add-permission', methods=['POST'])
@login_required
def add_permission():
    """添加权限"""
    try:
        name = request.form.get('name')
        description = request.form.get('description')
        
        # 验证权限名称是否已存在
        if Permission.query.filter_by(name=name).first():
            return jsonify({'success': False, 'message': '权限名称已存在'})
        
        permission = Permission(name=name, description=description)
        db.session.add(permission)
        db.session.commit()
        return jsonify({'success': True, 'message': '权限添加成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'添加失败: {str(e)}'})

@admin.route('/edit-permission/<int:permission_id>', methods=['GET', 'POST'])
@login_required
def edit_permission(permission_id):
    """编辑权限"""
    permission = Permission.query.get_or_404(permission_id)
    
    if request.method == 'GET':
        return render_template('permission_form.html', permission=permission)
    
    try:
        name = request.form.get('name')
        description = request.form.get('description')
        
        # 验证权限名称是否已存在（排除当前权限）
        existing = Permission.query.filter(Permission.name == name, Permission.id != permission_id).first()
        if existing:
            return jsonify({'success': False, 'message': '权限名称已存在'})
        
        permission.name = name
        permission.description = description
        db.session.commit()
        return jsonify({'success': True, 'message': '权限更新成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'更新失败: {str(e)}'})

@admin.route('/delete-permission/<int:permission_id>', methods=['POST'])
@login_required
def delete_permission(permission_id):
    """删除权限"""
    try:
        permission = Permission.query.get_or_404(permission_id)
        db.session.delete(permission)
        db.session.commit()
        return jsonify({'success': True, 'message': '权限删除成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'删除失败: {str(e)}'})

@admin.route('/role-permissions/<int:role_id>')
@login_required
def role_permissions(role_id):
    """角色权限分配页面"""
    role = Role.query.get_or_404(role_id)
    permissions = Permission.query.all()
    return render_template('role_permissions.html', role=role, permissions=permissions)

@admin.route('/save-role-permissions/<int:role_id>', methods=['POST'])
@login_required
def save_role_permissions(role_id):
    """保存角色权限分配"""
    try:
        role = Role.query.get_or_404(role_id)
        permission_ids = request.form.getlist('permission_ids[]', type=int)
        
        # 更新角色权限
        role.permissions = Permission.query.filter(Permission.id.in_(permission_ids)).all()
        db.session.commit()
        
        return jsonify({'success': True, 'message': '角色权限分配成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'分配失败: {str(e)}'})

@admin.route('/system-settings')
@login_required
def system_settings():
    # 获取所有系统设置
    settings_list = SystemSetting.query.all()
    settings = {}
    for setting in settings_list:
        settings[setting.key] = setting.value
    
    return render_template('system_settings.html', settings=settings)

@admin.route('/save-system-settings', methods=['POST'])
@login_required
def save_system_settings():
    app_name = request.form.get('app_name')
    app_logo = request.form.get('app_logo')
    app_description = request.form.get('app_description')
    
    # 保存应用名称
    if app_name:
        setting = SystemSetting.query.filter_by(key='app_name').first()
        if setting:
            setting.value = app_name
        else:
            setting = SystemSetting(key='app_name', value=app_name, description='应用名称')
            db.session.add(setting)
    
    # 保存应用LOGO
    if app_logo:
        setting = SystemSetting.query.filter_by(key='app_logo').first()
        if setting:
            setting.value = app_logo
        else:
            setting = SystemSetting(key='app_logo', value=app_logo, description='应用LOGO')
            db.session.add(setting)
    
    # 保存应用描述
    if app_description:
        setting = SystemSetting.query.filter_by(key='app_description').first()
        if setting:
            setting.value = app_description
        else:
            setting = SystemSetting(key='app_description', value=app_description, description='应用描述')
            db.session.add(setting)
    
    try:
        db.session.commit()
        return jsonify({'success': True, 'message': '系统设置保存成功'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'保存失败: {str(e)}'})

@admin.route('/upload-logo', methods=['POST'])
@login_required
def upload_logo():
    # 检查是否有文件上传
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '没有选择文件'})
    
    file = request.files['file']
    
    # 检查文件名是否为空
    if file.filename == '':
        return jsonify({'success': False, 'message': '没有选择文件'})
    
    # 检查文件类型
    if file and allowed_file(file.filename):
        # 确保上传目录存在
        upload_folder = os.path.join(current_app.root_path, 'static', 'uploads', 'logos')
        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)
        
        # 安全保存文件
        filename = secure_filename(file.filename)
        # 生成唯一文件名
        filename = f"logo_{os.path.splitext(filename)[0]}_{int(time.time())}{os.path.splitext(filename)[1]}"
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        
        # 构建文件URL
        logo_url = url_for('static', filename=f'uploads/logos/{filename}', _external=True)
        
        return jsonify({
            'success': True, 
            'message': '上传成功',
            'data': {'logo_url': logo_url}
        })
    else:
        return jsonify({'success': False, 'message': '文件类型不允许，只支持图片文件'})

# 允许的文件扩展名
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'svg'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# 导入time模块
import time
