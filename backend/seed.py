from extensions import db
from models import User, Department
from werkzeug.security import generate_password_hash

def seed_data():

    
    default_depts = [
        {"name": "Cardiology", "description": "Heart and blood vessel care."},
        {"name": "Oncology", "description": "Cancer diagnosis and treatment."},
        {"name": "General Medicine", "description": "Primary healthcare and checkups."},
        {"name": "Neurology", "description": "Disorders of the nervous system."}
    ]

    for dept_data in default_depts:
        exists = Department.query.filter_by(name=dept_data['name']).first()
        if not exists:
            new_dept = Department(
                name=dept_data['name'], 
                description=dept_data['description']
            )
            db.session.add(new_dept)
            print(f"--- Department Created: {dept_data['name']} ---")

    # 2. Seed Admin
    admin = User.query.filter_by(role='admin').first()
    if not admin:
        hashed_pw = generate_password_hash('admin123', method='pbkdf2:sha256')
        new_admin = User(
            username='admin', 
            password=hashed_pw, 
            role='admin',
            is_active=True
        )
        db.session.add(new_admin)
        print("--- Programmatic Admin Created (User: admin, Pass: admin123) ---")

    db.session.commit()