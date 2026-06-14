from flask import Blueprint, request, jsonify
from extensions import db
from models.models import MedicalHistory

medical_history_bp = Blueprint('medical_histories', __name__)

@medical_history_bp.route('/', methods=['GET'])
def get_medical_histories():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    resident_id = request.args.get('resident_id', type=int)
    
    query = MedicalHistory.query
    if resident_id:
        query = query.filter_by(resident_id=resident_id)
    
    pagination = query.order_by(MedicalHistory.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    histories = [h.to_dict() for h in pagination.items]
    
    return jsonify({
        'code': 200,
        'data': histories,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@medical_history_bp.route('/<int:history_id>', methods=['GET'])
def get_medical_history(history_id):
    history = MedicalHistory.query.get_or_404(history_id)
    return jsonify({'code': 200, 'data': history.to_dict()})

@medical_history_bp.route('/', methods=['POST'])
def create_medical_history():
    data = request.json
    history = MedicalHistory(
        resident_id=data['resident_id'],
        disease_name=data['disease_name'],
        diagnosis_date=data.get('diagnosis_date'),
        treatment=data.get('treatment'),
        status=data.get('status', 'active'),
        notes=data.get('notes')
    )
    db.session.add(history)
    db.session.commit()
    return jsonify({'code': 200, 'message': '病史记录添加成功', 'data': history.to_dict()}), 201

@medical_history_bp.route('/<int:history_id>', methods=['PUT'])
def update_medical_history(history_id):
    history = MedicalHistory.query.get_or_404(history_id)
    data = request.json
    history.disease_name = data.get('disease_name', history.disease_name)
    history.diagnosis_date = data.get('diagnosis_date', history.diagnosis_date)
    history.treatment = data.get('treatment', history.treatment)
    history.status = data.get('status', history.status)
    history.notes = data.get('notes', history.notes)
    db.session.commit()
    return jsonify({'code': 200, 'message': '病史记录更新成功', 'data': history.to_dict()})

@medical_history_bp.route('/<int:history_id>', methods=['DELETE'])
def delete_medical_history(history_id):
    history = MedicalHistory.query.get_or_404(history_id)
    db.session.delete(history)
    db.session.commit()
    return jsonify({'code': 200, 'message': '病史记录删除成功'})
