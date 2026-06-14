from flask import Blueprint, request, jsonify
from extensions import db
from models.models import HealthCheckRecord, Resident
from sqlalchemy import func

statistics_bp = Blueprint('statistics', __name__)

@statistics_bp.route('/age-distribution', methods=['GET'])
def age_distribution():
    residents = Resident.query.all()
    age_groups = {
        '0-18': 0,
        '19-35': 0,
        '36-59': 0,
        '60-79': 0,
        '80+': 0
    }
    
    for r in residents:
        if r.age <= 18:
            age_groups['0-18'] += 1
        elif r.age <= 35:
            age_groups['19-35'] += 1
        elif r.age <= 59:
            age_groups['36-59'] += 1
        elif r.age <= 79:
            age_groups['60-79'] += 1
        else:
            age_groups['80+'] += 1
    
    return jsonify({
        'code': 200,
        'data': age_groups
    })

@statistics_bp.route('/indicator-averages', methods=['GET'])
def indicator_averages():
    checks = HealthCheckRecord.query.all()
    
    total_bp_sys = total_bp_dia = total_bs = total_temp = total_hr = 0
    count_bp_sys = count_bp_dia = count_bs = count_temp = count_hr = 0
    
    for c in checks:
        if c.blood_pressure_systolic:
            total_bp_sys += c.blood_pressure_systolic
            count_bp_sys += 1
        if c.blood_pressure_diastolic:
            total_bp_dia += c.blood_pressure_diastolic
            count_bp_dia += 1
        if c.blood_sugar:
            total_bs += c.blood_sugar
            count_bs += 1
        if c.temperature:
            total_temp += c.temperature
            count_temp += 1
        if c.heart_rate:
            total_hr += c.heart_rate
            count_hr += 1
    
    return jsonify({
        'code': 200,
        'data': {
            'blood_pressure_systolic_avg': round(total_bp_sys / count_bp_sys, 2) if count_bp_sys > 0 else 0,
            'blood_pressure_diastolic_avg': round(total_bp_dia / count_bp_dia, 2) if count_bp_dia > 0 else 0,
            'blood_sugar_avg': round(total_bs / count_bs, 2) if count_bs > 0 else 0,
            'temperature_avg': round(total_temp / count_temp, 2) if count_temp > 0 else 0,
            'heart_rate_avg': round(total_hr / count_hr, 2) if count_hr > 0 else 0
        }
    })

@statistics_bp.route('/abnormal-count', methods=['GET'])
def abnormal_count():
    checks = HealthCheckRecord.query.all()
    
    abnormal_bp = 0
    abnormal_bs = 0
    abnormal_temp = 0
    
    for c in checks:
        if c.blood_pressure_systolic and c.blood_pressure_diastolic:
            if c.blood_pressure_systolic > 140 or c.blood_pressure_systolic < 90 or c.blood_pressure_diastolic > 90 or c.blood_pressure_diastolic < 60:
                abnormal_bp += 1
        if c.blood_sugar:
            if c.blood_sugar > 6.1 or c.blood_sugar < 3.9:
                abnormal_bs += 1
        if c.temperature:
            if c.temperature > 37.3 or c.temperature < 36.0:
                abnormal_temp += 1
    
    return jsonify({
        'code': 200,
        'data': {
            'abnormal_blood_pressure': abnormal_bp,
            'abnormal_blood_sugar': abnormal_bs,
            'abnormal_temperature': abnormal_temp,
            'total_checks': len(checks)
        }
    })

@statistics_bp.route('/overview', methods=['GET'])
def overview():
    total_residents = Resident.query.count()
    total_checks = HealthCheckRecord.query.count()
    total_appointments = db.session.query(func.count(HealthCheckRecord.check_id)).scalar()
    
    return jsonify({
        'code': 200,
        'data': {
            'total_residents': total_residents,
            'total_health_checks': total_checks,
            'total_appointments': total_appointments
        }
    })
