import getpass

from .db_utils import execute_sql


def register_user():
    print('\n-- 用户注册 --')
    username = input('用户名: ').strip()
    password = getpass.getpass('密码: ').strip()
    role = input('角色(admin/doctor/nurse): ').strip() or 'doctor'

    if not username or not password:
        print('用户名和密码不能为空。')
        return

    try:
        execute_sql(
            'INSERT INTO users (username, password, role) VALUES (?, ?, ?)',
            (username, password, role,),
            commit=True,
        )
        print('用户注册成功。')
    except Exception:
        print('用户名已存在或输入不合法，请更换用户名。')


def login_user():
    print('\n-- 用户登录 --')
    username = input('用户名: ').strip()
    password = getpass.getpass('密码: ').strip()
    row = execute_sql(
        'SELECT * FROM users WHERE username = ? AND password = ?',
        (username, password),
    ).fetchone()
    if row:
        print(f'欢迎 {row["username"]}，角色：{row["role"]}')
        return dict(row)
    print('用户名或密码错误。')
    return None


def change_password(user):
    print('\n-- 修改密码 --')
    old_password = getpass.getpass('当前密码: ').strip()
    if old_password != user['password']:
        print('当前密码不正确。')
        return
    new_password = getpass.getpass('新密码: ').strip()
    confirm = getpass.getpass('确认新密码: ').strip()
    if not new_password or new_password != confirm:
        print('两次密码输入不一致，或密码为空。')
        return
    execute_sql(
        'UPDATE users SET password = ? WHERE uid = ?',
        (new_password, user['uid']),
        commit=True,
    )
    user['password'] = new_password
    print('密码修改成功。')
