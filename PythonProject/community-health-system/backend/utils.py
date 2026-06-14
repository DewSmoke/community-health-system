"""
工具函数模块
提供通用的辅助功能
"""
from functools import wraps
from flask import jsonify, request
from datetime import datetime


def success_response(data=None, message='操作成功', code=200):
    """统一成功响应格式"""
    response = {
        'code': code,
        'message': message
    }
    if data is not None:
        response['data'] = data
    return jsonify(response)


def error_response(message='操作失败', code=400):
    """统一错误响应格式"""
    return jsonify({
        'code': code,
        'message': message
    }), code


def paginate_response(query, page, per_page):
    """分页查询通用函数"""
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    return {
        'items': pagination.items,
        'total': pagination.total,
        'page': page,
        'per_page': per_page,
        'pages': pagination.pages
    }


def validate_required_fields(data, required_fields):
    """验证必填字段"""
    missing_fields = []
    for field in required_fields:
        if field not in data or not data[field]:
            missing_fields.append(field)

    if missing_fields:
        return False, f"缺少必填字段: {', '.join(missing_fields)}"
    return True, None


def format_datetime(dt):
    """格式化日期时间"""
    if dt:
        return dt.strftime('%Y-%m-%d %H:%M:%S')
    return None


def format_date(d):
    """格式化日期"""
    if d:
        return d.strftime('%Y-%m-%d')
    return None


def parse_datetime(dt_str):
    """解析日期时间字符串"""
    if not dt_str:
        return None
    try:
        return datetime.fromisoformat(dt_str)
    except ValueError:
        return None
