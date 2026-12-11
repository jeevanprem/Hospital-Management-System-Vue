
from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import create_access_token
from extensions import db
from models import User, Patient

from tasks.emails import send_html_email
auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if User.query.filter_by(username=data['username']).first():
        return jsonify({"msg": "Username already exists"}), 400
    
    hashed_pw = generate_password_hash(data['password'], method='pbkdf2:sha256')
    new_user = User(username=data['username'], password=hashed_pw, role='patient')
    db.session.add(new_user)
    db.session.flush() 
    
    new_patient = Patient(id=new_user.id, contact=data.get('contact'), address=data.get('address'))
    db.session.add(new_patient)
    db.session.commit()
    patient_email = data.get('email', 'faltuemailhbro@gmail.com') 
    
    html_msg = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px; color: #333;">
        <h2 style="color: #0d6efd;">Welcome to the Hospital Portal! 🏥</h2>
        <p>Hello <b>{data['username']}</b>,</p>
        <p>Your patient account has been successfully created.</p>
        
        <table style="width: 100%; max-width: 400px; border-collapse: collapse; margin-top: 15px; background-color: #f8f9fa;">
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Role:</b></td>
                <td style="padding: 10px; border: 1px solid #ddd;">Patient</td>
            </tr>
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Username:</b></td>
                <td style="padding: 10px; border: 1px solid #ddd;">{data['username']}</td>
            </tr>
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Password:</b></td>
                <td style="padding: 10px; border: 1px solid #ddd;">{data['password']}</td>
            </tr>
        </table>
        
        <p style="margin-top: 20px;">Please log in and update your password immediately.</p>
        <p>Best Regards,<br><b>Hospital Management System</b></p>
    </div>
    """
    
    send_html_email.delay(patient_email, "Welcome to HMS!", html_msg)
    
    return jsonify({"msg": "Patient registered successfully"}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({"msg": "Invalid credentials"}), 401
    
    if not user.is_active:
        return jsonify({"msg": "Account is blacklisted. Contact Admin."}), 403
    
    access_token = create_access_token(
        identity=str(user.id), 
        additional_claims={"role": user.role}
    )
    return jsonify(access_token=access_token, role=user.role, username=user.username), 200