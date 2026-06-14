#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
添加测试医生排班数据
"""
import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from app import create_app
from extensions import db
from models.models import DoctorSchedule, User
from datetime import date, timedelta

app = create_app()

with app.app_context():
    # 获取所有医生
    doctors = User.query.filter_by(role='doctor', status='active').all()

    if not doctors:
        print("没有找到医生用户，请先添加医生账号")
        exit(1)

    print(f"找到 {len(doctors)} 位医生")

    # 清空旧的排班
    DoctorSchedule.query.delete()

    today = date.today()
    tomorrow = today + timedelta(days=1)

    # 为每位医生添加今天和明天的排班
    for doctor in doctors:
        print(f"\n为医生 {doctor.name} 添加排班...")

        # 今天的排班
        schedules_today = [
            DoctorSchedule(
                doctor_id=doctor.user_id,
                schedule_date=today,
                shift='morning',
                max_consultations=10,
                notes=f'{doctor.name}上午值班'
            ),
            DoctorSchedule(
                doctor_id=doctor.user_id,
                schedule_date=today,
                shift='afternoon',
                max_consultations=10,
                notes=f'{doctor.name}下午值班'
            )
        ]

        # 明天的排班
        schedules_tomorrow = [
            DoctorSchedule(
                doctor_id=doctor.user_id,
                schedule_date=tomorrow,
                shift='morning',
                max_consultations=8,
                notes=f'{doctor.name}上午值班'
            ),
            DoctorSchedule(
                doctor_id=doctor.user_id,
                schedule_date=tomorrow,
                shift='evening',
                max_consultations=8,
                notes=f'{doctor.name}晚上值班'
            )
        ]

        for schedule in schedules_today + schedules_tomorrow:
            db.session.add(schedule)
            print(f"  添加: {schedule.schedule_date} {schedule.shift}")

    db.session.commit()
    print("\n排班数据添加成功！")

    # 显示今日值班医生
    print("\n" + "="*50)
    print("今日值班医生:")
    print("="*50)
    today_schedules = DoctorSchedule.query.filter_by(schedule_date=today).all()
    for schedule in today_schedules:
        shift_name = {'morning': '上午', 'afternoon': '下午', 'evening': '晚上'}[schedule.shift]
        print(f"  {schedule.doctor.name} ({schedule.doctor.department}) - {shift_name}")
