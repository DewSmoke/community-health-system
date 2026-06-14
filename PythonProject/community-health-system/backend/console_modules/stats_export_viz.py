import csv

import matplotlib.pyplot as plt

from .db_utils import execute_sql


def count_hypertension():
    row = execute_sql(
        "SELECT COUNT(*) AS count FROM health WHERE blood_pressure LIKE '%/%' AND (CAST(substr(blood_pressure, 1, instr(blood_pressure, '/')-1) AS INTEGER) >= 140 OR CAST(substr(blood_pressure, instr(blood_pressure, '/')+1) AS INTEGER) >= 90)"
    ).fetchone()
    return row['count'] if row else 0


def count_hyperglycemia():
    row = execute_sql('SELECT COUNT(*) AS count FROM health WHERE blood_sugar >= 7.0').fetchone()
    return row['count'] if row else 0


def age_group_distribution():
    sql = '''SELECT
        SUM(CASE WHEN age < 18 THEN 1 ELSE 0 END) AS age_0_17,
        SUM(CASE WHEN age BETWEEN 18 AND 44 THEN 1 ELSE 0 END) AS age_18_44,
        SUM(CASE WHEN age BETWEEN 45 AND 59 THEN 1 ELSE 0 END) AS age_45_59,
        SUM(CASE WHEN age >= 60 THEN 1 ELSE 0 END) AS age_60_plus
        FROM health'''
    rows = execute_sql(sql).fetchone()
    return {k: rows[k] for k in rows.keys()} if rows else {}


def print_statistics():
    print('\n-- 健康数据统计 --')
    print('高血压人数:', count_hypertension())
    print('高血糖人数:', count_hyperglycemia())
    groups = age_group_distribution()
    print('年龄段统计:', groups)
    total = sum(groups.values())
    if total:
        for label, count in groups.items():
            print(f'  {label}: {count} ({count / total * 100:.1f}%)')


def export_to_csv():
    print('\n-- 导出CSV --')
    query = input('请输入要导出的SQL查询(默认全部健康记录): ').strip() or 'SELECT * FROM health'
    filename = input('输出文件名(例如 export.csv): ').strip() or 'export.csv'
    rows = execute_sql(query).fetchall()
    if not rows:
        print('无可导出数据。')
        return
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(rows[0].keys())
        for row in rows:
            writer.writerow([row[k] for k in row.keys()])
    print('已导出到', filename)


def export_to_txt():
    print('\n-- 导出TXT --')
    query = input('请输入要导出的SQL查询(默认全部健康记录): ').strip() or 'SELECT * FROM health'
    filename = input('输出文件名(例如 export.txt): ').strip() or 'export.txt'
    rows = execute_sql(query).fetchall()
    if not rows:
        print('无可导出数据。')
        return
    with open(filename, 'w', encoding='utf-8') as f:
        for row in rows:
            f.write(' | '.join(f'{k}: {row[k]}' for k in row.keys()) + '\n')
    print('已导出到', filename)


def plot_statistics():
    print('\n-- 可视化图表展示 --')
    total_rows = execute_sql('SELECT COUNT(*) AS count FROM health').fetchone()['count']
    if total_rows == 0:
        print('暂无数据，无法生成图表。')
        return

    hypertension = count_hypertension()
    hyperglycemia = count_hyperglycemia()
    normal = total_rows - hypertension - hyperglycemia
    if normal < 0:
        normal = 0

    plt.figure(figsize=(10, 6))
    plt.bar(['高血压', '高血糖', '健康'], [hypertension, hyperglycemia, normal], color=['red', 'orange', 'green'])
    plt.title('社区健康问题人数分布')
    plt.xlabel('类别')
    plt.ylabel('人数')
    plt.grid(axis='y')
    plt.tight_layout()
    plt.show()

    groups = age_group_distribution()
    labels = list(groups.keys())
    values = list(groups.values())
    plt.figure(figsize=(8, 8))
    plt.pie(values, labels=labels, autopct='%1.1f%%', startangle=140)
    plt.title('各年龄段健康人数占比')
    plt.tight_layout()
    plt.show()

    rows = execute_sql('SELECT check_date, COUNT(*) AS cnt FROM health GROUP BY check_date ORDER BY check_date').fetchall()
    if rows:
        dates = [row['check_date'] for row in rows]
        counts = [row['cnt'] for row in rows]
        plt.figure(figsize=(10, 6))
        plt.plot(dates, counts, marker='o')
        plt.title('按体检日期统计人数变化')
        plt.xlabel('体检日期')
        plt.ylabel('体检人数')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
