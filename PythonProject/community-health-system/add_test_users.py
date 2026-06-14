#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
快速添加测试用户到数据库
如果数据库中没有用户，运行此脚本可快速添加测试账号
"""
import sys
import os

# 添加backend目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from extensions import db
from models.models import User
from app import create_app

def add_test_users():
    """添加测试用户"""
    app = create_app()

    with app.app_context():
        # 检查是否已有用户
        existing_users = User.query.count()
        if existing_users > 0:
            print(f"⚠ 数据库中已有 {existing_users} 个用户")
            confirm = input("是否要清空现有用户并重新添加？(yes/no): ")
            if confirm.lower() != 'yes':
                print("操作已取消")
                return

            # 删除所有现有用户
            User.query.delete()
            db.session.commit()
            print("✓ 已清空现有用户")

        # 添加测试用户
        test_users = [
            {
                'username': 'admin',
                'password': 'admin123',
                'name': '系统管理员',
                'role': 'admin',
                'department': '管理处',
                'title': '管理员',
                'phone': '13800000001',
                'email': 'admin@example.com'
            },
            {
                'username': 'doctor1',
                'password': 'doctor123',
                'name': '张医生',
                'role': 'doctor',
                'department': '内科',
                'title': '主任医师',
                'phone': '13800000002',
                'email': 'doctor1@example.com'
            },
            {
                'username': 'doctor2',
                'password': 'doctor123',
                'name': '李医生',
                'role': 'doctor',
                'department': '外科',
                'title': '副主任医师',
                'phone': '13800000003',
                'email': 'doctor2@example.com'
            },
            {
                'username': 'nurse1',
                'password': 'nurse123',
                'name': '王护士',
                'role': 'nurse',
                'department': '护理部',
                'title': '护士长',
                'phone': '13800000004',
                'email': 'nurse1@example.com'
            }
        ]

        print("\n正在添加测试用户...")
        for user_data in test_users:
            user = User(**user_data)
            db.session.add(user)
            print(f"  ✓ 添加用户: {user_data['name']} ({user_data['username']})")

        db.session.commit()
        print("\n✅ 测试用户添加成功！\n")
        print("=" * 60)
        print("可用的测试账号：")
        print("=" * 60)
        print("| 角色      | 用户名    | 密码        |")
        print("|-----------|-----------|-------------|")
        print("| 管理员    | admin     | admin123    |")
        print("| 医生      | doctor1   | doctor123   |")
        print("| 医生      | doctor2   | doctor123   |")
        print("| 护士      | nurse1    | nurse123    |")
        print("=" * 60)
        print("\n现在可以使用这些账号登录系统了！")

if __name__ == '__main__':
    try:
        add_test_users()
    except Exception as e:
        print(f"\n❌ 错误: {str(e)}")
        print("\n可能的原因：")
        print("1. 数据库未创建或无法连接")
        print("2. backend/config.py 中的数据库配置不正确")
        print("3. 缺少必要的Python依赖包")
        print("\n请检查以上问题后重试")
        sys.exit(1)
