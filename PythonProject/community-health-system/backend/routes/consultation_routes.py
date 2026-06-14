from flask import Blueprint, request, jsonify
from extensions import db
from models.models import Consultation, ChatMessage, DoctorSchedule, User, Resident
from datetime import datetime, date
from sqlalchemy import or_, and_, func

consultation_bp = Blueprint('consultations', __name__)

@consultation_bp.route('/', methods=['GET'])
def get_consultations():
    """获取咨询列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    resident_id = request.args.get('resident_id', type=int)
    doctor_id = request.args.get('doctor_id', type=int)
    status = request.args.get('status', type=str)

    query = Consultation.query
    if resident_id:
        query = query.filter_by(resident_id=resident_id)
    if doctor_id:
        query = query.filter_by(doctor_id=doctor_id)
    if status:
        query = query.filter_by(status=status)

    pagination = query.order_by(Consultation.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    consultations = [c.to_dict() for c in pagination.items]

    return jsonify({
        'code': 200,
        'data': consultations,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@consultation_bp.route('/<int:consultation_id>', methods=['GET'])
def get_consultation(consultation_id):
    """获取单个咨询详情"""
    consultation = Consultation.query.get_or_404(consultation_id)
    return jsonify({'code': 200, 'data': consultation.to_dict()})

@consultation_bp.route('/', methods=['POST'])
def create_consultation():
    """创建新的咨询"""
    data = request.json

    # 验证必填字段
    if not data.get('resident_id') or not data.get('doctor_id'):
        return jsonify({'code': 400, 'message': '居民ID和医生ID不能为空'}), 400

    consultation = Consultation(
        resident_id=data['resident_id'],
        doctor_id=data['doctor_id'],
        question=data.get('question', ''),
        status='pending'
    )
    db.session.add(consultation)
    db.session.commit()

    # 如果有初始消息，创建第一条聊天消息
    if data.get('question'):
        message = ChatMessage(
            consultation_id=consultation.consultation_id,
            sender_id=data['resident_id'],
            sender_type='resident',
            message_content=data['question']
        )
        db.session.add(message)
        db.session.commit()

    return jsonify({'code': 200, 'message': '咨询创建成功', 'data': consultation.to_dict()}), 201

@consultation_bp.route('/<int:consultation_id>/status', methods=['PUT'])
def update_consultation_status(consultation_id):
    """更新咨询状态"""
    consultation = Consultation.query.get_or_404(consultation_id)
    data = request.json

    new_status = data.get('status')
    if new_status in ['pending', 'chatting', 'answered', 'cancelled']:
        consultation.status = new_status
        if new_status == 'answered':
            consultation.closed_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'code': 200, 'message': '状态更新成功', 'data': consultation.to_dict()})

    return jsonify({'code': 400, 'message': '无效的状态值'}), 400

@consultation_bp.route('/<int:consultation_id>', methods=['DELETE'])
def delete_consultation(consultation_id):
    """删除咨询"""
    consultation = Consultation.query.get_or_404(consultation_id)
    db.session.delete(consultation)
    db.session.commit()
    return jsonify({'code': 200, 'message': '咨询记录删除成功'})

# ==================== 聊天消息相关 API ====================

@consultation_bp.route('/<int:consultation_id>/messages', methods=['GET'])
def get_messages(consultation_id):
    """获取咨询的所有聊天消息"""
    consultation = Consultation.query.get_or_404(consultation_id)

    messages = ChatMessage.query.filter_by(consultation_id=consultation_id)\
        .order_by(ChatMessage.created_at.asc()).all()

    # 获取发送者信息
    result = []
    for msg in messages:
        msg_dict = msg.to_dict()

        # 获取发送者姓名
        if msg.sender_type == 'resident':
            resident = Resident.query.get(msg.sender_id)
            msg_dict['sender_name'] = resident.name if resident else '居民'
        else:
            doctor = User.query.get(msg.sender_id)
            msg_dict['sender_name'] = doctor.name if doctor else '医生'

        result.append(msg_dict)

    return jsonify({
        'code': 200,
        'data': result,
        'consultation': consultation.to_dict()
    })

@consultation_bp.route('/<int:consultation_id>/messages', methods=['POST'])
def send_message(consultation_id):
    """发送聊天消息"""
    consultation = Consultation.query.get_or_404(consultation_id)
    data = request.json

    # 验证必填字段
    if not data.get('sender_id') or not data.get('sender_type') or not data.get('message_content'):
        return jsonify({'code': 400, 'message': '缺少必填字段'}), 400

    # 创建消息
    message = ChatMessage(
        consultation_id=consultation_id,
        sender_id=data['sender_id'],
        sender_type=data['sender_type'],
        message_content=data['message_content'],
        message_type=data.get('message_type', 'text')
    )
    db.session.add(message)

    # 更新咨询状态
    if consultation.status == 'pending' and data['sender_type'] == 'doctor':
        consultation.status = 'chatting'

    db.session.commit()

    # 获取发送者姓名
    msg_dict = message.to_dict()
    if message.sender_type == 'resident':
        resident = Resident.query.get(message.sender_id)
        msg_dict['sender_name'] = resident.name if resident else '居民'
    else:
        doctor = User.query.get(message.sender_id)
        msg_dict['sender_name'] = doctor.name if doctor else '医生'

    return jsonify({'code': 200, 'message': '消息发送成功', 'data': msg_dict}), 201

@consultation_bp.route('/messages/<int:message_id>/read', methods=['PUT'])
def mark_message_read(message_id):
    """标记消息为已读"""
    message = ChatMessage.query.get_or_404(message_id)
    message.is_read = True
    db.session.commit()
    return jsonify({'code': 200, 'message': '标记成功'})

# ==================== 医生值班相关 API ====================

@consultation_bp.route('/schedules/today', methods=['GET'])
def get_today_schedules():
    """获取今日值班医生"""
    today = date.today()

    schedules = DoctorSchedule.query.filter_by(schedule_date=today)\
        .filter(DoctorSchedule.status.in_(['scheduled', 'in_progress']))\
        .all()

    return jsonify({
        'code': 200,
        'data': [s.to_dict() for s in schedules]
    })

@consultation_bp.route('/schedules', methods=['GET'])
def get_schedules():
    """获取医生值班列表"""
    date_str = request.args.get('date')
    doctor_id = request.args.get('doctor_id', type=int)

    query = DoctorSchedule.query

    if date_str:
        try:
            schedule_date = datetime.strptime(date_str, '%Y-%m-%d').date()
            query = query.filter_by(schedule_date=schedule_date)
        except ValueError:
            return jsonify({'code': 400, 'message': '日期格式错误'}), 400

    if doctor_id:
        query = query.filter_by(doctor_id=doctor_id)

    schedules = query.order_by(DoctorSchedule.schedule_date.desc()).all()

    return jsonify({
        'code': 200,
        'data': [s.to_dict() for s in schedules]
    })

@consultation_bp.route('/schedules', methods=['POST'])
def create_schedule():
    """创建医生值班"""
    data = request.json

    # 验证必填字段
    if not data.get('doctor_id') or not data.get('schedule_date') or not data.get('shift'):
        return jsonify({'code': 400, 'message': '缺少必填字段'}), 400

    try:
        schedule_date = datetime.strptime(data['schedule_date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'code': 400, 'message': '日期格式错误'}), 400

    # 检查是否已存在
    existing = DoctorSchedule.query.filter_by(
        doctor_id=data['doctor_id'],
        schedule_date=schedule_date,
        shift=data['shift']
    ).first()

    if existing:
        return jsonify({'code': 400, 'message': '该医生该时段已有排班'}), 400

    schedule = DoctorSchedule(
        doctor_id=data['doctor_id'],
        schedule_date=schedule_date,
        shift=data['shift'],
        max_consultations=data.get('max_consultations', 10),
        notes=data.get('notes')
    )
    db.session.add(schedule)
    db.session.commit()

    return jsonify({'code': 200, 'message': '排班创建成功', 'data': schedule.to_dict()}), 201

@consultation_bp.route('/schedules/<int:schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    """更新医生值班"""
    schedule = DoctorSchedule.query.get_or_404(schedule_id)
    data = request.json

    if 'status' in data:
        schedule.status = data['status']
    if 'max_consultations' in data:
        schedule.max_consultations = data['max_consultations']
    if 'notes' in data:
        schedule.notes = data['notes']

    db.session.commit()
    return jsonify({'code': 200, 'message': '更新成功', 'data': schedule.to_dict()})

@consultation_bp.route('/schedules/<int:schedule_id>', methods=['DELETE'])
def delete_schedule(schedule_id):
    """删除医生值班"""
    schedule = DoctorSchedule.query.get_or_404(schedule_id)
    db.session.delete(schedule)
    db.session.commit()
    return jsonify({'code': 200, 'message': '排班删除成功'})

# ==================== 统计相关 API ====================

@consultation_bp.route('/stats', methods=['GET'])
def get_consultation_stats():
    """获取咨询统计数据"""
    total_count = Consultation.query.count()
    pending_count = Consultation.query.filter_by(status='pending').count()
    chatting_count = Consultation.query.filter_by(status='chatting').count()
    answered_count = Consultation.query.filter_by(status='answered').count()

    return jsonify({
        'code': 200,
        'data': {
            'total': total_count,
            'pending': pending_count,
            'chatting': chatting_count,
            'answered': answered_count
        }
    })

@consultation_bp.route('/online-doctors', methods=['GET'])
def get_online_doctors():
    """获取当前在线/值班的医生"""
    today = date.today()

    # 获取今日值班医生
    schedules = DoctorSchedule.query.filter_by(schedule_date=today)\
        .filter(DoctorSchedule.status.in_(['scheduled', 'in_progress']))\
        .all()

    # 去重医生ID
    doctor_ids = list(set([s.doctor_id for s in schedules]))

    # 获取医生信息
    doctors = User.query.filter(User.user_id.in_(doctor_ids))\
        .filter_by(role='doctor', status='active').all()

    result = []
    for doctor in doctors:
        doctor_dict = doctor.to_dict()
        # 添加今日排班信息
        doctor_schedules = [s for s in schedules if s.doctor_id == doctor.user_id]
        doctor_dict['shifts'] = [{'shift': s.shift, 'available': s.max_consultations - s.current_consultations}
                                  for s in doctor_schedules]
        result.append(doctor_dict)

    return jsonify({
        'code': 200,
        'data': result
    })
