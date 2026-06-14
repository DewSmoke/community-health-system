import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'community_health.db')
DB_PATH = os.path.abspath(DB_PATH)
SCHEMA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sqlite_schema.sql')


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON;')
    return conn


def execute_sql(sql, params=None, commit=False):
    params = params or ()
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        if commit:
            conn.commit()
        return cursor


def execute_many(sql, params_list):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.executemany(sql, params_list)
        conn.commit()
        return cursor


def init_database():
    if not os.path.exists(DB_PATH):
        open(DB_PATH, 'a', encoding='utf-8').close()
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        sql = f.read()
    with get_connection() as conn:
        conn.executescript(sql)
        conn.commit()
    print('数据库已初始化：', DB_PATH)


def backup_database():
    from shutil import copyfile

    backup_name = input('请输入备份文件名(例如 backup.db): ').strip() or 'backup.db'
    copyfile(DB_PATH, backup_name)
    print('备份完成：', backup_name)


def restore_database():
    from shutil import copyfile

    backup_name = input('请输入备份文件名: ').strip()
    if not os.path.exists(backup_name):
        print('备份文件不存在。')
        return
    copyfile(backup_name, DB_PATH)
    print('恢复完成。')
