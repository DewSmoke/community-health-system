from flask import Flask, jsonify
from flask_cors import CORS
from extensions import db
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    CORS(app)

    with app.app_context():
        from models import models
        db.create_all()

    from routes.resident_routes import resident_bp
    from routes.health_check_routes import health_check_bp
    from routes.medical_history_routes import medical_history_bp
    from routes.appointment_routes import appointment_bp
    from routes.consultation_routes import consultation_bp
    from routes.medicine_routes import medicine_bp
    from routes.user_routes import user_bp
    from routes.health_knowledge_routes import health_knowledge_bp
    from routes.statistics_routes import statistics_bp
    from routes.alert_routes import alert_bp

    app.register_blueprint(resident_bp, url_prefix='/api/residents')
    app.register_blueprint(health_check_bp, url_prefix='/api/health-checks')
    app.register_blueprint(medical_history_bp, url_prefix='/api/medical-histories')
    app.register_blueprint(appointment_bp, url_prefix='/api/appointments')
    app.register_blueprint(consultation_bp, url_prefix='/api/consultations')
    app.register_blueprint(medicine_bp, url_prefix='/api/medicines')
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(health_knowledge_bp, url_prefix='/api/health-knowledge')
    app.register_blueprint(statistics_bp, url_prefix='/api/statistics')
    app.register_blueprint(alert_bp, url_prefix='/api/alerts')

    # 统一错误处理
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'code': 404, 'message': '资源未找到'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return jsonify({'code': 500, 'message': '服务器内部错误'}), 500

    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'code': 400, 'message': '请求参数错误'}), 400

    @app.errorhandler(Exception)
    def handle_exception(error):
        db.session.rollback()
        return jsonify({'code': 500, 'message': f'系统错误: {str(error)}'}), 500

    # 健康检查端点
    @app.route('/health')
    def health_check():
        return jsonify({'status': 'healthy', 'message': '系统运行正常'})

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000, host='0.0.0.0')
