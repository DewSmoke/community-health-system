from flask import Blueprint, request, jsonify
from extensions import db
from models.models import Medicine
from sqlalchemy import func

medicine_bp = Blueprint('medicines', __name__)


@medicine_bp.route('/', methods=['GET'])
def get_medicines():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '', type=str)
    category = request.args.get('category', '', type=str)

    query = Medicine.query
    if search:
        query = query.filter(Medicine.name.like(f'%{search}%') | Medicine.indications.like(f'%{search}%'))
    if category:
        query = query.filter_by(category=category)

    pagination = query.order_by(Medicine.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    medicines = [m.to_dict() for m in pagination.items]

    return jsonify({
        'code': 200,
        'data': medicines,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })


@medicine_bp.route('/<int:medicine_id>', methods=['GET'])
def get_medicine(medicine_id):
    medicine = Medicine.query.get_or_404(medicine_id)
    return jsonify({'code': 200, 'data': medicine.to_dict()})


@medicine_bp.route('/', methods=['POST'])
def create_medicine():
    data = request.json
    medicine = Medicine(
        name=data['name'],
        category=data.get('category'),
        specification=data.get('specification'),
        manufacturer=data.get('manufacturer'),
        indications=data.get('indications'),
        dosage=data.get('dosage'),
        contraindications=data.get('contraindications'),
        side_effects=data.get('side_effects'),
        storage=data.get('storage')
    )
    db.session.add(medicine)
    db.session.commit()
    return jsonify({'code': 200, 'message': '药品添加成功', 'data': medicine.to_dict()}), 201


@medicine_bp.route('/<int:medicine_id>', methods=['PUT'])
def update_medicine(medicine_id):
    medicine = Medicine.query.get_or_404(medicine_id)
    data = request.json
    medicine.name = data.get('name', medicine.name)
    medicine.category = data.get('category', medicine.category)
    medicine.specification = data.get('specification', medicine.specification)
    medicine.manufacturer = data.get('manufacturer', medicine.manufacturer)
    medicine.indications = data.get('indications', medicine.indications)
    medicine.dosage = data.get('dosage', medicine.dosage)
    medicine.contraindications = data.get('contraindications', medicine.contraindications)
    medicine.side_effects = data.get('side_effects', medicine.side_effects)
    medicine.storage = data.get('storage', medicine.storage)
    db.session.commit()
    return jsonify({'code': 200, 'message': '药品信息更新成功', 'data': medicine.to_dict()})


@medicine_bp.route('/<int:medicine_id>', methods=['DELETE'])
def delete_medicine(medicine_id):
    medicine = Medicine.query.get_or_404(medicine_id)
    db.session.delete(medicine)
    db.session.commit()
    return jsonify({'code': 200, 'message': '药品删除成功'})

@medicine_bp.route('/categories', methods=['GET'])
def get_categories():
    """获取所有药品分类及数量"""
    categories = db.session.query(
        Medicine.category,
        func.count(Medicine.medicine_id).label('count')
    ).group_by(Medicine.category).all()

    return jsonify({
        'code': 200,
        'data': [{'category': cat, 'count': count} for cat, count in categories if cat]
    })
