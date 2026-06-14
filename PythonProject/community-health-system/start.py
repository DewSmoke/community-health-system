import subprocess
import sys
import os
import time
import signal

def print_banner():
    print("=" * 60)
    print("    社区健康检测管理信息系统 - 一键启动脚本")
    print("=" * 60)
    print()

def start_backend():
    print("[1/2] 正在启动后端服务...")
    backend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backend')
    os.chdir(backend_dir)

    try:
        backend_process = subprocess.Popen(
            [sys.executable, 'app.py'],
            cwd=backend_dir
        )
        print(f"      后端进程已启动 (PID: {backend_process.pid})")
        return backend_process
    except Exception as e:
        print(f"      后端启动失败: {e}")
        return None

def start_frontend():
    print("[2/2] 正在启动前端服务...")
    frontend_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frontend')

    try:
        frontend_process = subprocess.Popen(
            ['npm', 'run', 'dev'],
            cwd=frontend_dir,
            shell=True
        )
        print(f"      前端进程已启动 (PID: {frontend_process.pid})")
        return frontend_process
    except Exception as e:
        print(f"      前端启动失败: {e}")
        return None

def main():
    print_banner()

    backend = start_backend()
    time.sleep(2)

    frontend = start_frontend()

    print()
    print("=" * 60)
    print("  系统启动完成！")
    print("  后端地址: http://127.0.0.1:5000")
    print("  前端地址: http://localhost:5173")
    print("  按 Ctrl+C 停止所有服务")
    print("=" * 60)
    print()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n正在停止服务...")
        if backend:
            backend.terminate()
        if frontend:
            frontend.terminate()
        print("所有服务已停止")

if __name__ == '__main__':
    main()
