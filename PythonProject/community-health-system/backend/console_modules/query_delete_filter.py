from .db_utils import execute_sql


def query_health_record():
    print('\n-- 查询健康信息 --')
    choice = input('1. 按编号查询  2. 按姓名查询  3. 浏览全部 请输入: ').strip()
    if choice == '1':
        record_id = input('请输入记录ID: ').strip()
        row = execute_sql('SELECT * FROM health WHERE id = ?', (record_id,)).fetchone()
        print(dict(row) if row else '未找到记录。')
    elif choice == '2':
        name = input('请输入姓名: ').strip()
        rows = execute_sql('SELECT * FROM health WHERE resident_name LIKE ?', (f'%{name}%',)).fetchall()
        if rows:
            for row in rows:
                print(dict(row))
        else:
            print('未找到记录。')
    else:
        rows = execute_sql('SELECT * FROM health ORDER BY check_date DESC').fetchall()
        for row in rows:
            print(dict(row))


def delete_health_record():
    print('\n-- 删除健康记录 --')
    record_id = input('请输入要删除的记录ID: ').strip()
    if not record_id:
        print('记录ID不能为空。')
        return
    execute_sql('DELETE FROM health WHERE id = ?', (record_id,), commit=True)
    print('记录已删除。')


def batch_delete_invalid_records():
    print('\n-- 批量删除无效体检记录 --')
    confirm = input('确认删除所有血糖/心率为空的记录？(y/n): ').strip().lower()
    if confirm != 'y':
        print('已取消。')
        return
    execute_sql('DELETE FROM health WHERE blood_sugar IS NULL OR heart_rate IS NULL', commit=True)
    print('无效记录已批量删除。')


def filter_sort_records():
    print('\n-- 筛选排序 --')
    age_min = input('年龄下限(回车忽略): ').strip()
    age_max = input('年龄上限(回车忽略): ').strip()
    bp_keyword = input('血压等级关键字(如 140/90、高血压)(回车忽略): ').strip()
    sugar_min = input('血糖下限(回车忽略): ').strip()
    sugar_max = input('血糖上限(回车忽略): ').strip()
    date_from = input('体检开始日期(YYYY-MM-DD, 回车忽略): ').strip()
    date_to = input('体检结束日期(YYYY-MM-DD, 回车忽略): ').strip()
    order_field = input('排序字段(check_date/blood_sugar/heart_rate/age): ').strip() or 'check_date'
    order_dir = input('排序方式(asc/desc): ').strip().lower() or 'desc'

    conditions = []
    params = []
    if age_min:
        conditions.append('age >= ?')
        params.append(int(age_min))
    if age_max:
        conditions.append('age <= ?')
        params.append(int(age_max))
    if bp_keyword:
        conditions.append('blood_pressure LIKE ?')
        params.append(f'%{bp_keyword}%')
    if sugar_min:
        conditions.append('blood_sugar >= ?')
        params.append(float(sugar_min))
    if sugar_max:
        conditions.append('blood_sugar <= ?')
        params.append(float(sugar_max))
    if date_from:
        conditions.append('check_date >= ?')
        params.append(date_from)
    if date_to:
        conditions.append('check_date <= ?')
        params.append(date_to)

    where_clause = ' AND '.join(conditions) if conditions else '1=1'
    order_clause = f'{order_field} {"ASC" if order_dir == "asc" else "DESC"}'
    rows = execute_sql(f'SELECT * FROM health WHERE {where_clause} ORDER BY {order_clause}', tuple(params)).fetchall()
    for row in rows:
        print(dict(row))
    print(f'共查询到 {len(rows)} 条记录。')
