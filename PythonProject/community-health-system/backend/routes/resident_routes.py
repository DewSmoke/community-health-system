from flask import Blueprint, request, jsonify, Response
from extensions import db
from models.models import Resident
import csv
import io
from datetime import datetime

resident_bp = Blueprint('residents', __name__)

@resident_bp.route('/', methods=['GET'])
def get_residents():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '', type=str)
    
    query = Resident.query
    if search:
        query = query.filter(Resident.name.like(f'%{search}%') | Resident.id_card.like(f'%{search}%') | Resident.phone.like(f'%{search}%'))
    
    pagination = query.order_by(Resident.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)
    residents = [r.to_dict() for r in pagination.items]
    
    return jsonify({
        'code': 200,
        'data': residents,
        'total': pagination.total,
        'page': page,
        'per_page': per_page
    })

@resident_bp.route('/<int:resident_id>', methods=['GET'])
def get_resident(resident_id):
    resident = Resident.query.get_or_404(resident_id)
    return jsonify({'code': 200, 'data': resident.to_dict()})

@resident_bp.route('/', methods=['POST'])
def create_resident():
    data = request.json
    resident = Resident(
        name=data['name'],
        gender=data['gender'],
        age=data['age'],
        id_card=data['id_card'],
        phone=data['phone'],
        address=data.get('address'),
        emergency_contact=data.get('emergency_contact'),
        emergency_phone=data.get('emergency_phone')
    )
    db.session.add(resident)
    db.session.commit()
    return jsonify({'code': 200, 'message': '居民添加成功', 'data': resident.to_dict()}), 201

@resident_bp.route('/<int:resident_id>', methods=['PUT'])
def update_resident(resident_id):
    resident = Resident.query.get_or_404(resident_id)
    data = request.json
    resident.name = data.get('name', resident.name)
    resident.gender = data.get('gender', resident.gender)
    resident.age = data.get('age', resident.age)
    resident.id_card = data.get('id_card', resident.id_card)
    resident.phone = data.get('phone', resident.phone)
    resident.address = data.get('address', resident.address)
    resident.emergency_contact = data.get('emergency_contact', resident.emergency_contact)
    resident.emergency_phone = data.get('emergency_phone', resident.emergency_phone)
    db.session.commit()
    return jsonify({'code': 200, 'message': '居民信息更新成功', 'data': resident.to_dict()})

@resident_bp.route('/<int:resident_id>', methods=['DELETE'])
def delete_resident(resident_id):
    resident = Resident.query.get_or_404(resident_id)
    db.session.delete(resident)
    db.session.commit()
    return jsonify({'code': 200, 'message': '居民删除成功'})

# CSV导出功能
@resident_bp.route('/export/csv', methods=['GET'])
def export_residents_csv():
    """导出所有居民信息为CSV格式"""
    # 查询所有居民数据
    residents = Resident.query.order_by(Resident.created_at.desc()).all()
    
    # 创建内存中的CSV文件
    output = io.StringIO()
    writer = csv.writer(output)
    
    # 写入表头
    writer.writerow(['姓名', '性别', '年龄', '身份证号', '联系电话', '家庭地址', '紧急联系人', '紧急联系电话', '创建时间'])
    
    # 写入数据行
    for resident in residents:
        writer.writerow([
            resident.name,
            resident.gender,
            resident.age,
            resident.id_card,
            resident.phone,
            resident.address or '',
            resident.emergency_contact or '',
            resident.emergency_phone or '',
            resident.created_at.strftime('%Y-%m-%d %H:%M:%S') if resident.created_at else ''
        ])
    
    # 生成响应
    output.seek(0)
    response = Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={
            'Content-Disposition': f'attachment; filename=residents_{datetime.now().strftime("%Y%m%d%H%M%S")}.csv'
        }
    )
    return response

# CSV导入功能
@resident_bp.route('/import/csv', methods=['POST'])
def import_residents_csv():
    """从CSV文件批量导入居民信息"""
    # 检查是否有文件
    if 'file' not in request.files:
        return jsonify({'code': 400, 'message': '请选择要上传的CSV文件'}), 400
    
    file = request.files['file']
    
    # 检查文件名
    if file.filename == '':
        return jsonify({'code': 400, 'message': '文件名为空'}), 400
    
    # 检查文件格式
    if not file.filename.endswith('.csv'):
        return jsonify({'code': 400, 'message': '请上传CSV格式文件'}), 400
    
    try:
        # 读取文件内容
        stream = io.StringIO(file.stream.read().decode('UTF-8'))
        reader = csv.reader(stream)
        
        # 跳过表头
        next(reader, None)
        
        # 存储导入结果
        imported_count = 0
        error_count = 0
        errors = []
        
        # 逐行处理数据
        for row_num, row in enumerate(reader, start=2):
            try:
                # 跳过空行
                if not row or len(row) < 5:
                    continue
                
                # 确保至少有必要的字段
                if len(row) < 5:
                    errors.append(f'第{row_num}行：数据不完整')
                    error_count += 1
                    continue
                
                # 解析数据（支持不同列数）
                name = row[0].strip() if len(row) > 0 else ''
                gender = row[1].strip() if len(row) > 1 else ''
                age = int(row[2].strip()) if len(row) > 2 and row[2].strip().isdigit() else 0
                id_card = row[3].strip() if len(row) > 3 else ''
                phone = row[4].strip() if len(row) > 4 else ''
                address = row[5].strip() if len(row) > 5 else ''
                emergency_contact = row[6].strip() if len(row) > 6 else ''
                emergency_phone = row[7].strip() if len(row) > 7 else ''
                
                # 验证必填字段
                if not name or not gender or not age or not id_card or not phone:
                    errors.append(f'第{row_num}行：必填字段不完整')
                    error_count += 1
                    continue
                
                # 检查是否已存在（根据身份证号）
                existing = Resident.query.filter_by(id_card=id_card).first()
                if existing:
                    errors.append(f'第{row_num}行：身份证号 {id_card} 已存在')
                    error_count += 1
                    continue
                
                # 创建新居民记录
                resident = Resident(
                    name=name,
                    gender=gender,
                    age=age,
                    id_card=id_card,
                    phone=phone,
                    address=address if address else None,
                    emergency_contact=emergency_contact if emergency_contact else None,
                    emergency_phone=emergency_phone if emergency_phone else None
                )
                db.session.add(resident)
                imported_count += 1
                
            except ValueError as e:
                errors.append(f'第{row_num}行：数据类型错误 - {str(e)}')
                error_count += 1
            except Exception as e:
                errors.append(f'第{row_num}行：{str(e)}')
                error_count += 1
        
        # 提交所有更改
        db.session.commit()
        
        # 返回导入结果
        message = f'导入完成：成功 {imported_count} 条'
        if error_count > 0:
            message += f'，失败 {error_count} 条'
        
        return jsonify({
            'code': 200,
            'message': message,
            'imported': imported_count,
            'failed': error_count,
            'errors': errors[:10] if len(errors) > 10 else errors  # 最多返回10个错误
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'code': 500, 'message': f'导入失败：{str(e)}'}), 500
