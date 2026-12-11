import os
import sys

# Ensure backend directory is on sys.path for serverless imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, jsonify
from flask_cors import CORS
from config import Config
from extensions import db, jwt, cache
from seed import seed_data

# Import Blueprints from the routes folder
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.doctor import doctor_bp
from routes.patient import patient_bp

def create_app():
    """Application Factory to initialize the HMS Backend."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # 1. Initialize Extensions
    # CORS allows your Vue.js app (usually on port 5173 or 8080) to talk to Flask
    CORS(app, resources={r"/api/*": {"origins": "*"}}) 
    
    db.init_app(app)
    jwt.init_app(app)
    cache.init_app(app)

    # 2. Register Blueprints (The "Routes")
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(doctor_bp, url_prefix='/api/doctor')
    app.register_blueprint(patient_bp, url_prefix='/api/patient')

    @app.route('/api/health', methods=['GET'])
    def health():
        return jsonify({"status": "ok"}), 200

    with app.app_context():
        db.create_all()
        try:
            seed_data()
            print("--- Database initialized and seeded successfully ---")
        except Exception as e:
            db.session.rollback()
            print(f"--- Error during seeding: {e} ---")

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Resource not found"}), 404

    @app.errorhandler(500)
    def internal_error(e):
        return jsonify({"error": "An internal server error occurred"}), 500

    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)