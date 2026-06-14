from flask import Blueprint, request, jsonify
from extensions import db
from models.models import HealthKnowledge
from sqlalchemy import func

health_knowledge_bp = Blueprint('health_knowledge', __name__)

@health_knowledge_bp.route('/', methods=['GET'])
def get_health_knowledge():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '', type=str)
    category = request.args.get('category', '', type=str)

    query = HealthKnowledge.query.filter_by(status='published')
    if search:
        query = query.filter(HealthKnowledge.title.like(f'%{search}%') | HealthKnowledge.content.like(f'%{search}%'))
    if category:
        query = query.filter_by(category=category)

    pagination = query.order_by(HealthKnowledge.publish_date.desc()).paginate(page=page, per_page=per_page, error_out=False)
    knowledge_list = [k.to_dict() for k in pagination.items]

    return jsonify({
        'code': 200,
        'data': knowledge_list,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@health_knowledge_bp.route('/<int:knowledge_id>', methods=['GET'])
def get_health_knowledge_detail(knowledge_id):
    knowledge = HealthKnowledge.query.get_or_404(knowledge_id)
    knowledge.views += 1
    db.session.commit()
    return jsonify({'code': 200, 'data': knowledge.to_dict()})

@health_knowledge_bp.route('/', methods=['POST'])
def create_health_knowledge():
    data = request.json
    knowledge = HealthKnowledge(
        title=data['title'],
        category=data.get('category'),
        content=data['content'],
        author_id=data.get('author_id')
    )
    db.session.add(knowledge)
    db.session.commit()
    return jsonify({'code': 200, 'message': '健康知识发布成功', 'data': knowledge.to_dict()}), 201

@health_knowledge_bp.route('/<int:knowledge_id>', methods=['PUT'])
def update_health_knowledge(knowledge_id):
    knowledge = HealthKnowledge.query.get_or_404(knowledge_id)
    data = request.json
    knowledge.title = data.get('title', knowledge.title)
    knowledge.category = data.get('category', knowledge.category)
    knowledge.content = data.get('content', knowledge.content)
    knowledge.status = data.get('status', knowledge.status)
    db.session.commit()
    return jsonify({'code': 200, 'message': '健康知识更新成功', 'data': knowledge.to_dict()})

@health_knowledge_bp.route('/<int:knowledge_id>', methods=['DELETE'])
def delete_health_knowledge(knowledge_id):
    knowledge = HealthKnowledge.query.get_or_404(knowledge_id)
    db.session.delete(knowledge)
    db.session.commit()
    return jsonify({'code': 200, 'message': '健康知识删除成功'})

@health_knowledge_bp.route('/categories', methods=['GET'])
def get_categories():
    """获取所有健康知识分类及数量"""
    categories = db.session.query(
        HealthKnowledge.category,
        func.count(HealthKnowledge.knowledge_id).label('count')
    ).filter_by(status='published').group_by(HealthKnowledge.category).all()

    return jsonify({
        'code': 200,
        'data': [{'category': cat, 'count': count} for cat, count in categories if cat]
    })
