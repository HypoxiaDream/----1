#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建管理员用户的脚本
"""

import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, User, Role, Permission

app = create_app()

with app.app_context():
    print("开始创建管理员用户...")
    
    # 创建数据库表
    db.create_all()
    print("✓ 数据库表创建完成")
    
    # 创建管理员角色
    admin_role = Role.query.filter_by(name='管理员').first()
    if not admin_role:
        admin_role = Role(name='管理员', description='系统管理员')
        db.session.add(admin_role)
        db.session.commit()
        print("✓ 管理员角色创建成功")
    else:
        print("✓ 管理员角色已存在")
    
    # 创建权限
    permissions_data = [
        ("view_users", "查看用户列表"),
        ("edit_users", "编辑用户信息"),
        ("manage_roles", "管理角色"),
        ("manage_permissions", "管理权限"),
        ("view_system_settings", "查看系统设置"),
        ("edit_system_settings", "编辑系统设置")
    ]
    
    for name, description in permissions_data:
        perm = Permission.query.filter_by(name=name).first()
        if not perm:
            perm = Permission(name=name, description=description)
            db.session.add(perm)
    
    db.session.commit()
    print(f"✓ 权限创建完成")
    
    # 为管理员角色分配所有权限
    all_permissions = Permission.query.all()
    admin_role.permissions = all_permissions
    db.session.commit()
    print("✓ 管理员角色权限分配完成")
    
    # 创建管理员用户
    admin_user = User.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = User(
            username='admin',
            email='admin@example.com',
            role_id=admin_role.id
        )
        admin_user.set_password('admin123')  # 使用set_password方法设置密码
        db.session.add(admin_user)
        db.session.commit()
        print("✓ 管理员用户创建成功")
        print("\n管理员用户信息：")
        print(f"用户名: {admin_user.username}")
        print(f"密码: admin123")
        print(f"邮箱: {admin_user.email}")
        print(f"角色: {admin_user.role.name}")
    else:
        print("✓ 管理员用户已存在")
        print("\n管理员用户信息：")
        print(f"用户名: {admin_user.username}")
        print(f"密码: admin123")
        print(f"邮箱: {admin_user.email}")
        print(f"角色: {admin_user.role.name}")
    
    print("\n管理员用户创建过程完成！")
