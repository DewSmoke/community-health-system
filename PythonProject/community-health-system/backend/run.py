import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app import create_app
    print("Creating app...")
    app = create_app()
    print("App created successfully!")
    with app.app_context():
        from app import db
        db.create_all()
        print("Database tables created!")
    print("Starting server on http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
