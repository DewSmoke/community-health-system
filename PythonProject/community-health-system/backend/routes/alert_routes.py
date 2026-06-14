from flask import Blueprint, request, jsonify
from extensions import db
from models.models import HealthCheckRecord

alert_bp = Blueprint('alerts', __name__)

BLOOD_PRESSURE_SYS_HIGH = 140
BLOOD_PRESSURE_SYS_LOW = 90
BLOOD_PRESSURE_DIA_HIGH = 90
BLOOD_PRESSURE_DIA_LOW = 60
BLOOD_SUGAR_HIGH = 6.1
BLOOD_SUGAR_LOW = 3.9
TEMPERATURE_HIGH = 37.3
TEMPERATURE_LOW = 36.0
HEART_RATE_HIGH = 100
HEART_RATE_LOW = 60

@alert_bp.route('/', methods=['GET'])
def get_alerts():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    checks = HealthCheckRecord.query.order_by(HealthCheckRecord.check_date.desc()).all()
    alerts = []
    
    for c in checks:
        alert_items = []
        
        if c.blood_pressure_systolic:
            if c.blood_pressure_systolic > BLOOD_PRESSURE_SYS_HIGH:
                alert_items.append(f"收缩压偏高: {c.blood_pressure_systolic} mmHg (正常: {BLOOD_PRESSURE_SYS_LOW}-{BLOOD_PRESSURE_SYS_HIGH})")
            elif c.blood_pressure_systolic < BLOOD_PRESSURE_SYS_LOW:
                alert_items.append(f"收缩压偏低: {c.blood_pressure_systolic} mmHg (正常: {BLOOD_PRESSURE_SYS_LOW}-{BLOOD_PRESSURE_SYS_HIGH})")
        
        if c.blood_pressure_diastolic:
            if c.blood_pressure_diastolic > BLOOD_PRESSURE_DIA_HIGH:
                alert_items.append(f"舒张压偏高: {c.blood_pressure_diastolic} mmHg (正常: {BLOOD_PRESSURE_DIA_LOW}-{BLOOD_PRESSURE_DIA_HIGH})")
            elif c.blood_pressure_diastolic < BLOOD_PRESSURE_DIA_LOW:
                alert_items.append(f"舒张压偏低: {c.blood_pressure_diastolic} mmHg (正常: {BLOOD_PRESSURE_DIA_LOW}-{BLOOD_PRESSURE_DIA_HIGH})")
        
        if c.blood_sugar:
            if c.blood_sugar > BLOOD_SUGAR_HIGH:
                alert_items.append(f"血糖偏高: {c.blood_sugar} mmol/L (正常: {BLOOD_SUGAR_LOW}-{BLOOD_SUGAR_HIGH})")
            elif c.blood_sugar < BLOOD_SUGAR_LOW:
                alert_items.append(f"血糖偏低: {c.blood_sugar} mmol/L (正常: {BLOOD_SUGAR_LOW}-{BLOOD_SUGAR_HIGH})")
        
        if c.temperature:
            if c.temperature > TEMPERATURE_HIGH:
                alert_items.append(f"体温偏高: {c.temperature} °C (正常: {TEMPERATURE_LOW}-{TEMPERATURE_HIGH})")
            elif c.temperature < TEMPERATURE_LOW:
                alert_items.append(f"体温偏低: {c.temperature} °C (正常: {TEMPERATURE_LOW}-{TEMPERATURE_HIGH})")
        
        if c.heart_rate:
            if c.heart_rate > HEART_RATE_HIGH:
                alert_items.append(f"心率偏高: {c.heart_rate} 次/分 (正常: {HEART_RATE_LOW}-{HEART_RATE_HIGH})")
            elif c.heart_rate < HEART_RATE_LOW:
                alert_items.append(f"心率偏低: {c.heart_rate} 次/分 (正常: {HEART_RATE_LOW}-{HEART_RATE_HIGH})")
        
        if alert_items:
            alerts.append({
                'check_id': c.check_id,
                'resident_id': c.resident_id,
                'resident_name': c.resident.name if c.resident else 'Unknown',
                'check_date': c.check_date.strftime('%Y-%m-%d %H:%M:%S') if c.check_date else None,
                'alerts': alert_items
            })
    
    start = (page - 1) * per_page
    end = start + per_page
    paginated_alerts = alerts[start:end]
    
    return jsonify({
        'code': 200,
        'data': paginated_alerts,
        'total': len(alerts),
        'page': page,
        'per_page': per_page
    })
