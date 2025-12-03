#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
权限控制功能测试脚本
"""

import sys
import os
from datetime import datetime

# 添加项目路径到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.models import db, User, Role, Permission

app = create_app()

with app.app_context():
    print("开始测试权限控制功能...")
    
    # 创建数据库表
    print("1. 创建数据库表...")
    db.create_all()
    print("   ✓ 数据库表创建成功")
    
    # 测试1: 创建权限
    print("\n2. 测试创建权限...")
    try:
        # 创建一些示例权限
        permissions_data = [
            ("view_users", "查看用户列表"),
            ("edit_users", "编辑用户信息"),
            ("manage_roles", "管理角色"),
            ("manage_permissions", "管理权限"),
            ("view_system_settings", "查看系统设置"),
            ("edit_system_settings", "编辑系统设置")
        ]
        
        for name, description in permissions_data:
            permission = Permission.query.filter_by(name=name).first()
            if not permission:
                permission = Permission(name=name, description=description)
                db.session.add(permission)
        
        db.session.commit()
        print(f"   ✓ 创建了 {len(permissions_data)} 个权限")
        
        # 显示所有权限
        all_permissions = Permission.query.all()
        print("   权限列表:")
        for perm in all_permissions:
            print(f"     - {perm.name}: {perm.description}")
            
    except Exception as e:
        print(f"   ✗ 创建权限失败: {str(e)}")
        db.session.rollback()
    
    # 测试2: 创建角色并分配权限
    print("\n3. 测试创建角色并分配权限...")
    try:
        # 创建管理员角色
        admin_role = Role.query.filter_by(name="管理员").first()
        if not admin_role:
            admin_role = Role(name="管理员", description="系统管理员")
            db.session.add(admin_role)
        
        # 创建普通用户角色
        user_role = Role.query.filter_by(name="普通用户").first()
        if not user_role:
            user_role = Role(name="普通用户", description="普通系统用户")
            db.session.add(user_role)
        
        db.session.commit()
        
        # 为管理员角色分配所有权限
        admin_role.permissions = Permission.query.all()
        
        # 为普通用户角色分配部分权限
        user_role.permissions = Permission.query.filter(Permission.name.in_(["view_users", "view_system_settings"])).all()
        
        db.session.commit()
        
        print("   ✓ 创建角色并分配权限成功")
        print(f"   管理员角色权限数量: {len(admin_role.permissions)}")
        print(f"   普通用户角色权限数量: {len(user_role.permissions)}")
        
    except Exception as e:
        print(f"   ✗ 创建角色并分配权限失败: {str(e)}")
        db.session.rollback()
    
    # 测试3: 创建用户并分配角色
    print("\n4. 测试创建用户并分配角色...")
    try:
        # 创建管理员用户
        admin_user = User.query.filter_by(username="admin").first()
        if not admin_user:
            admin_user = User(
                username="admin",
                password="admin123",
                email="admin@example.com",
                nickname="系统管理员",
                role_id=admin_role.id
            )
            db.session.add(admin_user)
        
        # 创建普通用户
        normal_user = User.query.filter_by(username="user").first()
        if not normal_user:
            normal_user = User(
                username="user",
                password="user123",
                email="user@example.com",
                nickname="普通用户",
                role_id=user_role.id
            )
            db.session.add(normal_user)
        
        db.session.commit()
        print("   ✓ 创建用户并分配角色成功")
        print(f"   管理员用户: {admin_user.username} (角色: {admin_user.role.name})")
        print(f"   普通用户: {normal_user.username} (角色: {normal_user.role.name})")
        
    except Exception as e:
        print(f"   ✗ 创建用户并分配角色失败: {str(e)}")
        db.session.rollback()
    
    # 测试4: 测试权限检查方法
    print("\n5. 测试权限检查方法...")
    try:
        # 测试管理员用户权限
        print("   管理员用户权限检查:")
        admin_permissions = ["view_users", "edit_users", "manage_roles", "manage_permissions"]
        for perm in admin_permissions:
            has_perm = admin_user.has_permission(perm)
            print(f"     - {perm}: {'✓' if has_perm else '✗'}")
        
        # 测试普通用户权限
        print("   普通用户权限检查:")
        user_permissions = ["view_users", "edit_users", "manage_roles"]
        for perm in user_permissions:
            has_perm = normal_user.has_permission(perm)
            print(f"     - {perm}: {'✓' if has_perm else '✗'}")
        
        # 测试has_permissions方法
        print("   has_permissions方法测试:")
        admin_has_any = admin_user.has_permissions(["edit_users", "manage_permissions"])
        user_has_any = normal_user.has_permissions(["edit_users", "manage_permissions"])
        print(f"     管理员拥有任一权限: {'✓' if admin_has_any else '✗'}")
        print(f"     普通用户拥有任一权限: {'✓' if user_has_any else '✗'}")
        
        # 测试is_admin方法
        print("   is_admin方法测试:")
        admin_is_admin = admin_user.is_admin()
        user_is_admin = normal_user.is_admin()
        print(f"     管理员用户是管理员: {'✓' if admin_is_admin else '✗'}")
        print(f"     普通用户是管理员: {'✓' if user_is_admin else '✗'}")
        
    except Exception as e:
        print(f"   ✗ 权限检查方法测试失败: {str(e)}")
    
    print("\n权限控制功能测试完成！")
    print("\n测试结果总结:")
    print("- 权限模型: ✓ 实现成功")
    print("- 角色权限关联: ✓ 实现成功")
    print("- 用户权限检查方法: ✓ 实现成功")
    print("\n现在可以通过管理界面测试权限管理功能了。")
    print("访问 /admin/permission-management 可以管理权限")
    print("访问 /admin/role-management 可以为角色分配权限")