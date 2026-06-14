from flask import Blueprint, request, jsonify
from extensions import db
from models.models import DoctorAppointment, DoctorWorkSchedule, AppointmentReminder, User, Resident
from datetime import datetime, timedelta
from sqlalchemy import func, and_, or_

appointment_bp = Blueprint('appointments', __name__)

@appointment_bp.route('/', methods=['GET'])
def get_appointments():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    resident_id = request.args.get('resident_id', type=int)
    doctor_id = request.args.get('doctor_id', type=int)
    status = request.args.get('status', type=str)

    query = DoctorAppointment.query
    if resident_id:
        query = query.filter_by(resident_id=resident_id)
    if doctor_id:
        query = query.filter_by(doctor_id=doctor_id)
    if status:
        query = query.filter_by(status=status)

    pagination = query.order_by(DoctorAppointment.appointment_date.desc()).paginate(page=page, per_page=per_page, error_out=False)
    appointments = [a.to_dict() for a in pagination.items]

    return jsonify({
        'code': 200,
        'data': appointments,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@appointment_bp.route('/<int:appointment_id>', methods=['GET'])
def get_appointment(appointment_id):
    appointment = DoctorAppointment.query.get_or_404(appointment_id)
    return jsonify({'code': 200, 'data': appointment.to_dict()})

@appointment_bp.route('/', methods=['POST'])
def create_appointment():
    data = request.json

    # 冲突检测
    appointment_date = datetime.fromisoformat(data['appointment_date'])
    time_slot = data.get('time_slot')

    if time_slot:
        # 检查该医生在该时间段是否已有预约
        existing = DoctorAppointment.query.filter(
            DoctorAppointment.doctor_id == data['doctor_id'],
            func.date(DoctorAppointment.appointment_date) == appointment_date.date(),
            DoctorAppointment.time_slot == time_slot,
            DoctorAppointment.status.in_(['pending', 'confirmed'])
        ).all()

        # 获取该医生该时间段的最大预约数
        day_of_week = appointment_date.isoweekday()
        work_schedule = DoctorWorkSchedule.query.filter_by(
            doctor_id=data['doctor_id'],
            day_of_week=day_of_week,
            time_slot=time_slot,
            is_active=True
        ).first()

        if work_schedule:
            if len(existing) >= work_schedule.max_appointments:
                return jsonify({
                    'code': 400,
                    'message': f'该时间段预约已满（最多{work_schedule.max_appointments}人）'
                }), 400
        else:
            return jsonify({
                'code': 400,
                'message': '医生该时间段不接诊'
            }), 400

    appointment = DoctorAppointment(
        resident_id=data['resident_id'],
        doctor_id=data['doctor_id'],
        appointment_date=appointment_date,
        time_slot=time_slot,
        reason=data.get('reason'),
        notes=data.get('notes')
    )
    db.session.add(appointment)
    db.session.commit()

    # 创建提醒
    reminder = AppointmentReminder(
        appointment_id=appointment.appointment_id,
        reminder_type='one_day_before'
    )
    db.session.add(reminder)
    db.session.commit()

    return jsonify({'code': 200, 'message': '预约成功', 'data': appointment.to_dict()}), 201

@appointment_bp.route('/<int:appointment_id>', methods=['PUT'])
def update_appointment(appointment_id):
    appointment = DoctorAppointment.query.get_or_404(appointment_id)
    data = request.json

    if 'appointment_date' in data:
        appointment.appointment_date = datetime.fromisoformat(data['appointment_date'])
    if 'time_slot' in data:
        appointment.time_slot = data['time_slot']

    appointment.doctor_id = data.get('doctor_id', appointment.doctor_id)
    appointment.reason = data.get('reason', appointment.reason)
    appointment.status = data.get('status', appointment.status)
    appointment.notes = data.get('notes', appointment.notes)
    db.session.commit()
    return jsonify({'code': 200, 'message': '预约更新成功', 'data': appointment.to_dict()})

@appointment_bp.route('/<int:appointment_id>', methods=['DELETE'])
def delete_appointment(appointment_id):
    appointment = DoctorAppointment.query.get_or_404(appointment_id)
    db.session.delete(appointment)
    db.session.commit()
    return jsonify({'code': 200, 'message': '预约取消成功'})

# ==================== 日历视图 API ====================

@appointment_bp.route('/calendar', methods=['GET'])
def get_calendar_appointments():
    """获取日历视图的预约数据"""
    year = request.args.get('year', type=int)
    month = request.args.get('month', type=int)
    doctor_id = request.args.get('doctor_id', type=int)

    if not year or not month:
        return jsonify({'code': 400, 'message': '缺少年份或月份参数'}), 400

    # 获取该月的第一天和最后一天
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)

    query = DoctorAppointment.query.filter(
        DoctorAppointment.appointment_date >= start_date,
        DoctorAppointment.appointment_date < end_date
    )

    if doctor_id:
        query = query.filter_by(doctor_id=doctor_id)

    appointments = query.all()

    # 按日期分组
    calendar_data = {}
    for apt in appointments:
        date_key = apt.appointment_date.strftime('%Y-%m-%d')
        if date_key not in calendar_data:
            calendar_data[date_key] = []
        calendar_data[date_key].append(apt.to_dict())

    return jsonify({
        'code': 200,
        'data': calendar_data
    })

@appointment_bp.route('/available-slots', methods=['GET'])
def get_available_slots():
    """获取可用的预约时间段"""
    doctor_id = request.args.get('doctor_id', type=int, required=True)
    date_str = request.args.get('date', required=True)

    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d')
    except ValueError:
        return jsonify({'code': 400, 'message': '日期格式错误'}), 400

    day_of_week = target_date.isoweekday()

    # 获取医生该天的工作时间段
    work_schedules = DoctorWorkSchedule.query.filter_by(
        doctor_id=doctor_id,
        day_of_week=day_of_week,
        is_active=True
    ).all()

    if not work_schedules:
        return jsonify({
            'code': 200,
            'data': [],
            'message': '医生该天不接诊'
        })

    # 获取该天已有的预约
    existing_appointments = DoctorAppointment.query.filter(
        DoctorAppointment.doctor_id == doctor_id,
        func.date(DoctorAppointment.appointment_date) == target_date.date(),
        DoctorAppointment.status.in_(['pending', 'confirmed'])
    ).all()

    # 统计每个时间段的预约数
    slot_counts = {}
    for apt in existing_appointments:
        slot = apt.time_slot
        slot_counts[slot] = slot_counts.get(slot, 0) + 1

    # 构建可用时间段列表
    available_slots = []
    for schedule in work_schedules:
        current_count = slot_counts.get(schedule.time_slot, 0)
        available_slots.append({
            'time_slot': schedule.time_slot,
            'time_label': get_time_slot_label(schedule.time_slot),
            'max_appointments': schedule.max_appointments,
            'current_appointments': current_count,
            'available': schedule.max_appointments - current_count,
            'is_available': current_count < schedule.max_appointments
        })

    return jsonify({
        'code': 200,
        'data': available_slots
    })

# ==================== 工作时间段管理 API ====================

@appointment_bp.route('/work-schedules', methods=['GET'])
def get_work_schedules():
    """获取医生工作时间段"""
    doctor_id = request.args.get('doctor_id', type=int)

    query = DoctorWorkSchedule.query
    if doctor_id:
        query = query.filter_by(doctor_id=doctor_id)

    schedules = query.all()
    return jsonify({
        'code': 200,
        'data': [s.to_dict() for s in schedules]
    })

@appointment_bp.route('/work-schedules', methods=['POST'])
def create_work_schedule():
    """创建医生工作时间段"""
    data = request.json

    # 检查是否已存在
    existing = DoctorWorkSchedule.query.filter_by(
        doctor_id=data['doctor_id'],
        day_of_week=data['day_of_week'],
        time_slot=data['time_slot']
    ).first()

    if existing:
        return jsonify({'code': 400, 'message': '该工作时间段已存在'}), 400

    schedule = DoctorWorkSchedule(
        doctor_id=data['doctor_id'],
        day_of_week=data['day_of_week'],
        time_slot=data['time_slot'],
        max_appointments=data.get('max_appointments', 5),
        is_active=data.get('is_active', True)
    )
    db.session.add(schedule)
    db.session.commit()

    return jsonify({'code': 200, 'message': '工作时间段创建成功', 'data': schedule.to_dict()}), 201

@appointment_bp.route('/work-schedules/<int:schedule_id>', methods=['PUT'])
def update_work_schedule(schedule_id):
    """更新医生工作时间段"""
    schedule = DoctorWorkSchedule.query.get_or_404(schedule_id)
    data = request.json

    if 'max_appointments' in data:
        schedule.max_appointments = data['max_appointments']
    if 'is_active' in data:
        schedule.is_active = data['is_active']

    db.session.commit()
    return jsonify({'code': 200, 'message': '工作时间段更新成功', 'data': schedule.to_dict()})

@appointment_bp.route('/work-schedules/<int:schedule_id>', methods=['DELETE'])
def delete_work_schedule(schedule_id):
    """删除医生工作时间段"""
    schedule = DoctorWorkSchedule.query.get_or_404(schedule_id)
    db.session.delete(schedule)
    db.session.commit()
    return jsonify({'code': 200, 'message': '工作时间段删除成功'})

# ==================== 统计 API ====================

@appointment_bp.route('/statistics', methods=['GET'])
def get_appointment_statistics():
    """获取预约统计数据"""
    doctor_id = request.args.get('doctor_id', type=int)
    start_date_str = request.args.get('start_date')
    end_date_str = request.args.get('end_date')

    query = DoctorAppointment.query

    if doctor_id:
        query = query.filter_by(doctor_id=doctor_id)

    if start_date_str and end_date_str:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d')
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d') + timedelta(days=1)
        query = query.filter(
            DoctorAppointment.appointment_date >= start_date,
            DoctorAppointment.appointment_date < end_date
        )

    total_appointments = query.count()
    completed = query.filter_by(status='completed').count()
    cancelled = query.filter_by(status='cancelled').count()
    pending = query.filter_by(status='pending').count()
    confirmed = query.filter_by(status='confirmed').count()

    completion_rate = (completed / total_appointments * 100) if total_appointments > 0 else 0

    # 按医生统计
    if not doctor_id:
        doctor_stats = db.session.query(
            DoctorAppointment.doctor_id,
            User.name,
            func.count(DoctorAppointment.appointment_id).label('count')
        ).join(User, DoctorAppointment.doctor_id == User.user_id)\
         .group_by(DoctorAppointment.doctor_id, User.name)\
         .all()

        doctor_statistics = [
            {'doctor_id': stat[0], 'doctor_name': stat[1], 'appointment_count': stat[2]}
            for stat in doctor_stats
        ]
    else:
        doctor_statistics = []

    return jsonify({
        'code': 200,
        'data': {
            'total_appointments': total_appointments,
            'completed': completed,
            'cancelled': cancelled,
            'pending': pending,
            'confirmed': confirmed,
            'completion_rate': round(completion_rate, 2),
            'doctor_statistics': doctor_statistics
        }
    })

# ==================== 辅助函数 ====================

def get_time_slot_label(time_slot):
    """获取时间段标签"""
    labels = {
        'morning': '上午 (08:00-12:00)',
        'afternoon': '下午 (14:00-18:00)',
        'evening': '晚上 (19:00-21:00)'
    }
    return labels.get(time_slot, time_slot)
