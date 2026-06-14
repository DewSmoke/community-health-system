from flask import Blueprint, request, jsonify, Response
from extensions import db
from models.models import HealthCheckRecord, Resident
import csv
import io
from datetime import datetime, timedelta
from sqlalchemy import func

health_check_bp = Blueprint('health_checks', __name__)

@health_check_bp.route('/', methods=['GET'])
def get_health_checks():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    resident_id = request.args.get('resident_id', type=int)
    
    query = HealthCheckRecord.query
    if resident_id:
        query = query.filter_by(resident_id=resident_id)
    
    pagination = query.order_by(HealthCheckRecord.check_date.desc()).paginate(page=page, per_page=per_page, error_out=False)
    checks = [c.to_dict() for c in pagination.items]
    
    return jsonify({
        'code': 200,
        'data': checks,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@health_check_bp.route('/<int:check_id>', methods=['GET'])
def get_health_check(check_id):
    check = HealthCheckRecord.query.get_or_404(check_id)
    return jsonify({'code': 200, 'data': check.to_dict()})

@health_check_bp.route('/', methods=['POST'])
def create_health_check():
    data = request.json
    check = HealthCheckRecord(
        resident_id=data['resident_id'],
        operator_id=data.get('operator_id'),
        blood_pressure_systolic=data.get('blood_pressure_systolic'),
        blood_pressure_diastolic=data.get('blood_pressure_diastolic'),
        blood_sugar=data.get('blood_sugar'),
        temperature=data.get('temperature'),
        heart_rate=data.get('heart_rate'),
        notes=data.get('notes')
    )
    db.session.add(check)
    db.session.commit()
    return jsonify({'code': 200, 'message': '健康检测记录添加成功', 'data': check.to_dict()}), 201

@health_check_bp.route('/<int:check_id>', methods=['PUT'])
def update_health_check(check_id):
    check = HealthCheckRecord.query.get_or_404(check_id)
    data = request.json
    check.blood_pressure_systolic = data.get('blood_pressure_systolic', check.blood_pressure_systolic)
    check.blood_pressure_diastolic = data.get('blood_pressure_diastolic', check.blood_pressure_diastolic)
    check.blood_sugar = data.get('blood_sugar', check.blood_sugar)
    check.temperature = data.get('temperature', check.temperature)
    check.heart_rate = data.get('heart_rate', check.heart_rate)
    check.notes = data.get('notes', check.notes)
    db.session.commit()
    return jsonify({'code': 200, 'message': '健康检测记录更新成功', 'data': check.to_dict()})

@health_check_bp.route('/<int:check_id>', methods=['DELETE'])
def delete_health_check(check_id):
    check = HealthCheckRecord.query.get_or_404(check_id)
    db.session.delete(check)
    db.session.commit()
    return jsonify({'code': 200, 'message': '健康检测记录删除成功'})

# CSV导出功能
@health_check_bp.route('/export/csv', methods=['GET'])
def export_health_checks_csv():
    """导出健康检测记录为CSV格式"""
    resident_id = request.args.get('resident_id', type=int)
    
    query = HealthCheckRecord.query
    if resident_id:
        query = query.filter_by(resident_id=resident_id)
    
    checks = query.order_by(HealthCheckRecord.check_date.desc()).all()
    
    # 创建内存中的CSV文件
    output = io.StringIO()
    writer = csv.writer(output)
    
    # 写入表头
    writer.writerow([
        '检测ID', '居民ID', '居民姓名', '收缩压(mmHg)', '舒张压(mmHg)', 
        '血糖(mmol/L)', '体温(°C)', '心率(次/分)', '检测时间', '备注'
    ])
    
    # 写入数据行
    for check in checks:
        # 获取居民姓名
        resident = Resident.query.get(check.resident_id)
        resident_name = resident.name if resident else '未知'
        
        writer.writerow([
            check.check_id,
            check.resident_id,
            resident_name,
            check.blood_pressure_systolic or '',
            check.blood_pressure_diastolic or '',
            check.blood_sugar or '',
            check.temperature or '',
            check.heart_rate or '',
            check.check_date.strftime('%Y-%m-%d %H:%M:%S') if check.check_date else '',
            check.notes or ''
        ])
    
    # 生成响应
    output.seek(0)
    response = Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename=health_checks_{datetime.now().strftime("%Y%m%d%H%M%S")}.csv'
        }
    )
    return response

# 健康报告生成接口
@health_check_bp.route('/report/<int:resident_id>', methods=['GET'])
def generate_health_report(resident_id):
    """生成居民健康报告数据"""
    days = request.args.get('days', 30, type=int)  # 默认30天

    # 获取居民信息
    resident = Resident.query.get_or_404(resident_id)

    # 获取指定天数内的检测记录
    start_date = datetime.now() - timedelta(days=days)
    checks = HealthCheckRecord.query.filter(
        HealthCheckRecord.resident_id == resident_id,
        HealthCheckRecord.check_date >= start_date
    ).order_by(HealthCheckRecord.check_date.asc()).all()

    if not checks:
        return jsonify({
            'code': 404,
            'message': f'最近{days}天内没有检测记录'
        }), 404

    # 统计分析
    bp_systolic_values = [c.blood_pressure_systolic for c in checks if c.blood_pressure_systolic]
    bp_diastolic_values = [c.blood_pressure_diastolic for c in checks if c.blood_pressure_diastolic]
    blood_sugar_values = [c.blood_sugar for c in checks if c.blood_sugar]
    temperature_values = [c.temperature for c in checks if c.temperature]
    heart_rate_values = [c.heart_rate for c in checks if c.heart_rate]

    report_data = {
        'resident_info': {
            'resident_id': resident.resident_id,
            'name': resident.name,
            'gender': resident.gender,
            'age': resident.age,
            'phone': resident.phone,
            'address': resident.address
        },
        'report_period': {
            'start_date': start_date.strftime('%Y-%m-%d'),
            'end_date': datetime.now().strftime('%Y-%m-%d'),
            'days': days,
            'total_checks': len(checks)
        },
        'statistics': {
            'blood_pressure_systolic': {
                'avg': round(sum(bp_systolic_values) / len(bp_systolic_values), 1) if bp_systolic_values else None,
                'max': max(bp_systolic_values) if bp_systolic_values else None,
                'min': min(bp_systolic_values) if bp_systolic_values else None,
                'abnormal_count': len([v for v in bp_systolic_values if v >= 140 or v < 90])
            },
            'blood_pressure_diastolic': {
                'avg': round(sum(bp_diastolic_values) / len(bp_diastolic_values), 1) if bp_diastolic_values else None,
                'max': max(bp_diastolic_values) if bp_diastolic_values else None,
                'min': min(bp_diastolic_values) if bp_diastolic_values else None,
                'abnormal_count': len([v for v in bp_diastolic_values if v >= 90 or v < 60])
            },
            'blood_sugar': {
                'avg': round(sum(blood_sugar_values) / len(blood_sugar_values), 2) if blood_sugar_values else None,
                'max': max(blood_sugar_values) if blood_sugar_values else None,
                'min': min(blood_sugar_values) if blood_sugar_values else None,
                'abnormal_count': len([v for v in blood_sugar_values if v < 3.9 or v > 6.1])
            },
            'temperature': {
                'avg': round(sum(temperature_values) / len(temperature_values), 1) if temperature_values else None,
                'max': max(temperature_values) if temperature_values else None,
                'min': min(temperature_values) if temperature_values else None,
                'abnormal_count': len([v for v in temperature_values if v < 36.0 or v > 37.3])
            },
            'heart_rate': {
                'avg': round(sum(heart_rate_values) / len(heart_rate_values), 0) if heart_rate_values else None,
                'max': max(heart_rate_values) if heart_rate_values else None,
                'min': min(heart_rate_values) if heart_rate_values else None,
                'abnormal_count': len([v for v in heart_rate_values if v < 60 or v > 100])
            }
        },
        'trend_data': {
            'dates': [c.check_date.strftime('%Y-%m-%d') for c in checks],
            'blood_pressure_systolic': bp_systolic_values,
            'blood_pressure_diastolic': bp_diastolic_values,
            'blood_sugar': blood_sugar_values,
            'temperature': temperature_values,
            'heart_rate': heart_rate_values
        },
        'health_advice': generate_health_advice(report_data.get('statistics', {})),
        'generated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    }

    return jsonify({
        'code': 200,
        'data': report_data
    })

def generate_health_advice(statistics):
    """根据统计数据生成健康建议"""
    advice = []

    # 血压建议
    if statistics.get('blood_pressure_systolic', {}).get('abnormal_count', 0) > 0:
        avg_bp = statistics['blood_pressure_systolic'].get('avg', 0)
        if avg_bp >= 140:
            advice.append({
                'category': '血压管理',
                'level': 'warning',
                'content': '您的平均收缩压偏高，建议：1.低盐饮食 2.规律运动 3.控制体重 4.定期监测 5.必要时就医'
            })

    # 血糖建议
    if statistics.get('blood_sugar', {}).get('abnormal_count', 0) > 0:
        avg_bs = statistics['blood_sugar'].get('avg', 0)
        if avg_bs > 6.1:
            advice.append({
                'category': '血糖管理',
                'level': 'warning',
                'content': '您的平均血糖偏高，建议：1.控制碳水化合物摄入 2.增加膳食纤维 3.规律运动 4.监测血糖变化'
            })

    # 体温建议
    if statistics.get('temperature', {}).get('abnormal_count', 0) > 2:
        advice.append({
            'category': '体温监测',
            'level': 'info',
            'content': '近期体温波动较大，建议注意保暖，如持续异常请就医检查'
        })

    # 心率建议
    if statistics.get('heart_rate', {}).get('abnormal_count', 0) > 0:
        advice.append({
            'category': '心率管理',
            'level': 'info',
            'content': '心率偶有异常，建议：1.避免剧烈运动 2.保持情绪稳定 3.充足睡眠 4.如有不适及时就医'
        })

    # 通用建议
    advice.append({
        'category': '日常保健',
        'level': 'success',
        'content': '保持规律作息、均衡饮食、适量运动、定期体检，维护身体健康'
    })

    return advice

