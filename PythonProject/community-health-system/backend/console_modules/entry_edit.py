from datetime import datetime

from .db_utils import execute_sql


def validate_health_data(record):
    try:
        if not record['resident_name']:
            raise ValueError('姓名不能为空')
        if not 0 < int(record['age']) <= 120:
            raise ValueError('年龄应在1-120之间')
        if record['gender'] not in ('男', '女', '未知'):
            raise ValueError('性别应为 男/女/未知')
        if record['blood_sugar']:
            float(record['blood_sugar'])
        if record['heart_rate']:
            int(record['heart_rate'])
        if record['height']:
            float(record['height'])
        if record['weight']:
            float(record['weight'])
        datetime.strptime(record['check_date'], '%Y-%m-%d')
        return True
    except Exception as ex:
        print('数据校验失败：', ex)
        return False


def add_health_record():
    print('\n-- 新增居民健康信息 --')
    record = {
        'resident_name': input('姓名: ').strip(),
        'age': input('年龄: ').strip(),
        'gender': input('性别(男/女/未知): ').strip() or '未知',
        'blood_pressure': input('血压(例如 120/80): ').strip(),
        'blood_sugar': input('血糖(mmol/L): ').strip(),
        'heart_rate': input('心率(bpm): ').strip(),
        'height': input('身高(cm): ').strip(),
        'weight': input('体重(kg): ').strip(),
        'check_date': input('体检日期(YYYY-MM-DD): ').strip() or datetime.today().strftime('%Y-%m-%d'),
        'health_state': input('健康状况: ').strip(),
        'address': input('社区住址: ').strip(),
        'notes': input('备注: ').strip(),
    }
    if not validate_health_data(record):
        return
    execute_sql(
        'INSERT INTO health (resident_name, age, gender, blood_pressure, blood_sugar, heart_rate, height, weight, check_date, health_state, address, notes) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
        (
            record['resident_name'],
            int(record['age']),
            record['gender'],
            record['blood_pressure'],
            float(record['blood_sugar']) if record['blood_sugar'] else None,
            int(record['heart_rate']) if record['heart_rate'] else None,
            float(record['height']) if record['height'] else None,
            float(record['weight']) if record['weight'] else None,
            record['check_date'],
            record['health_state'],
            record['address'],
            record['notes'],
        ),
        commit=True,
    )
    print('健康信息已录入。')


def edit_health_record():
    print('\n-- 修改居民健康信息 --')
    record_id = input('请输入居民编号(id)或按回车跳过: ').strip()
    name = input('请输入姓名或按回车跳过: ').strip()
    if record_id:
        row = execute_sql('SELECT * FROM health WHERE id = ?', (record_id,)).fetchone()
    elif name:
        row = execute_sql('SELECT * FROM health WHERE resident_name = ? LIMIT 1', (name,)).fetchone()
    else:
        print('必须输入编号或姓名。')
        return
    if not row:
        print('未找到记录。')
        return
    record = dict(row)
    print('当前记录：', record)
    updated = {}
    for key in ['resident_name', 'age', 'gender', 'blood_pressure', 'blood_sugar', 'heart_rate', 'height', 'weight', 'check_date', 'health_state', 'address', 'notes']:
        value = input(f'{key} [{record[key]}]: ').strip()
        if value:
            updated[key] = value
    updated_record = {**record, **updated}
    if not validate_health_data(updated_record):
        return
    execute_sql(
        'UPDATE health SET resident_name = ?, age = ?, gender = ?, blood_pressure = ?, blood_sugar = ?, heart_rate = ?, height = ?, weight = ?, check_date = ?, health_state = ?, address = ?, notes = ? WHERE id = ?',
        (
            updated_record['resident_name'],
            int(updated_record['age']),
            updated_record['gender'],
            updated_record['blood_pressure'],
            float(updated_record['blood_sugar']) if updated_record['blood_sugar'] else None,
            int(updated_record['heart_rate']) if updated_record['heart_rate'] else None,
            float(updated_record['height']) if updated_record['height'] else None,
            float(updated_record['weight']) if updated_record['weight'] else None,
            updated_record['check_date'],
            updated_record['health_state'],
            updated_record['address'],
            updated_record['notes'],
            record['id'],
        ),
        commit=True,
    )
    print('健康信息已更新。')
