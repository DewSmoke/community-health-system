#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
社区健康检测管理系统 - 快速启动脚本
"""
import os
import sys
import subprocess
import time
import platform

def check_python_version():
    """检查Python版本"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ 错误: 需要 Python 3.8 或更高版本")
        print(f"   当前版本: Python {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✓ Python 版本检查通过: {version.major}.{version.minor}.{version.micro}")
    return True

def check_mysql_connection():
    """检查MySQL连接"""
    try:
        import pymysql
        from backend.config import Config

        conn = pymysql.connect(
            host=Config.MYSQL_HOST,
            port=Config.MYSQL_PORT,
            user=Config.MYSQL_USER,
            password=Config.MYSQL_PASSWORD
        )
        conn.close()
        print("✓ MySQL 连接成功")
        return True
    except ImportError:
        print("⚠ pymysql 未安装，请先安装依赖")
        return False
    except Exception as e:
        print(f"❌ MySQL 连接失败: {str(e)}")
        print("   请检查 backend/config.py 中的数据库配置")
        return False

def install_backend_dependencies():
    """安装后端依赖"""
    print("\n正在安装后端依赖...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "backend/requirements.txt"], check=True)
        print("✓ 后端依赖安装成功")
        return True
    except subprocess.CalledProcessError:
        print("❌ 后端依赖安装失败")
        return False

def install_frontend_dependencies():
    """安装前端依赖"""
    print("\n正在安装前端依赖...")
    try:
        os.chdir("frontend")
        subprocess.run(["npm", "install"], check=True, shell=True)
        os.chdir("..")
        print("✓ 前端依赖安装成功")
        return True
    except subprocess.CalledProcessError:
        print("❌ 前端依赖安装失败")
        print("   请确保已安装 Node.js 和 npm")
        os.chdir("..")
        return False

def start_backend():
    """启动后端服务"""
    print("\n启动后端服务...")
    try:
        os.chdir("backend")
        if platform.system() == 'Windows':
            subprocess.Popen([sys.executable, "app.py"], creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen([sys.executable, "app.py"])
        os.chdir("..")
        print("✓ 后端服务启动成功 (http://localhost:5000)")
        return True
    except Exception as e:
        print(f"❌ 后端服务启动失败: {str(e)}")
        os.chdir("..")
        return False

def start_frontend():
    """启动前端服务"""
    print("\n启动前端服务...")
    try:
        os.chdir("frontend")
        if platform.system() == 'Windows':
            subprocess.Popen(["npm", "run", "dev"], shell=True, creationflags=subprocess.CREATE_NEW_CONSOLE)
        else:
            subprocess.Popen(["npm", "run", "dev"], shell=True)
        os.chdir("..")
        print("✓ 前端服务启动成功 (http://localhost:3000)")
        return True
    except Exception as e:
        print(f"❌ 前端服务启动失败: {str(e)}")
        os.chdir("..")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("社区健康检测管理信息系统 - 快速启动")
    print("=" * 60)

    # 检查Python版本
    if not check_python_version():
        return

    # 询问是否需要安装依赖
    install_deps = input("\n是否需要安装/更新依赖? (y/n, 默认n): ").lower()
    if install_deps == 'y':
        if not install_backend_dependencies():
            return
        if not install_frontend_dependencies():
            print("⚠ 前端依赖安装失败，但可以继续启动后端")

    # 检查MySQL连接
    if not check_mysql_connection():
        print("\n⚠ 无法连接到MySQL，请先配置数据库")
        print("   1. 在MySQL中创建数据库: community_health")
        print("   2. 导入初始化脚本: backend/init_db.sql")
        print("   3. 修改 backend/config.py 中的数据库配置")
        cont = input("\n是否继续启动服务? (y/n, 默认n): ").lower()
        if cont != 'y':
            return

    # 启动服务
    print("\n" + "=" * 60)
    print("正在启动服务...")
    print("=" * 60)

    backend_ok = start_backend()
    time.sleep(2)  # 等待后端启动

    frontend_ok = start_frontend()

    if backend_ok or frontend_ok:
        print("\n" + "=" * 60)
        print("启动完成!")
        print("=" * 60)
        if backend_ok:
            print("后端地址: http://localhost:5000")
            print("API文档: http://localhost:5000/health")
        if frontend_ok:
            print("前端地址: http://localhost:3000")
        print("\n默认登录账号:")
        print("  管理员: admin / admin123")
        print("  医生:   doctor1 / doctor123")
        print("  护士:   nurse1 / nurse123")
        print("\n按 Ctrl+C 停止服务")
        print("=" * 60)

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\n正在停止服务...")
            print("服务已停止")
    else:
        print("\n❌ 服务启动失败，请检查错误信息")

if __name__ == "__main__":
    main()
