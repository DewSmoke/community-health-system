from flask import Blueprint, request, jsonify
from extensions import db
from models.models import User
from werkzeug.security import generate_password_hash, check_password_hash

user_bp = Blueprint('users', __name__)

@user_bp.route('/', methods=['GET'])
def get_users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    role = request.args.get('role', type=str)

    query = User.query
    if role:
        query = query.filter_by(role=role)

    pagination = query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    users = [u.to_dict() for u in pagination.items]

    return jsonify({
        'code': 200,
        'data': users,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@user_bp.route('/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify({'code': 200, 'data': user.to_dict()})

@user_bp.route('/', methods=['POST'])
def create_user():
    data = request.json

    # 检查用户名是否已存在
    existing_user = User.query.filter_by(username=data['username']).first()
    if existing_user:
        return jsonify({'code': 400, 'message': '用户名已存在'}), 400

    user = User(
        username=data['username'],
        password=data['password'],  # 注意：生产环境应使用密码哈希
        name=data['name'],
        role=data['role'],
        phone=data.get('phone'),
        email=data.get('email'),
        department=data.get('department'),
        title=data.get('title')
    )
    db.session.add(user)
    db.session.commit()
    return jsonify({'code': 200, 'message': '用户添加成功', 'data': user.to_dict()}), 201

@user_bp.route('/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.json
    user.name = data.get('name', user.name)
    user.phone = data.get('phone', user.phone)
    user.email = data.get('email', user.email)
    user.department = data.get('department', user.department)
    user.title = data.get('title', user.title)
    user.status = data.get('status', user.status)
    if 'password' in data and data['password']:
        user.password = data['password']
    db.session.commit()
    return jsonify({'code': 200, 'message': '用户信息更新成功', 'data': user.to_dict()})

@user_bp.route('/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'code': 200, 'message': '用户删除成功'})

@user_bp.route('/login', methods=['POST'])
def login():
    data = request.json

    if not data.get('username') or not data.get('password'):
        return jsonify({'code': 400, 'message': '用户名和密码不能为空'}), 400

    user = User.query.filter_by(username=data['username']).first()

    if not user:
        return jsonify({'code': 401, 'message': '用户不存在'}), 401

    # 简单密码验证（生产环境应使用密码哈希）
    if user.password != data['password']:
        return jsonify({'code': 401, 'message': '密码错误'}), 401

    if user.status != 'active':
        return jsonify({'code': 403, 'message': '账号已被禁用'}), 403

    return jsonify({'code': 200, 'message': '登录成功', 'data': user.to_dict()})

@user_bp.route('/doctors', methods=['GET'])
def get_doctors():
    """获取所有医生列表"""
    doctors = User.query.filter_by(role='doctor', status='active').all()
    return jsonify({
        'code': 200,
        'data': [d.to_dict() for d in doctors]
    })

