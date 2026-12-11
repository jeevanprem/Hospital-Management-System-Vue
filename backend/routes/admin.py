from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt
from functools import wraps
from extensions import db
from models import User, Doctor, Patient, Appointment, Department,Treatment
from werkzeug.security import generate_password_hash
from tasks.emails import send_html_email

admin_bp = Blueprint('admin', __name__)

def admin_only(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if claims.get('role') != 'admin':
            return jsonify({"msg": "Admin access required"}), 403
        return fn(*args, **kwargs)
    return wrapper

@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
@admin_only
def get_stats():
    return jsonify({
        "doctors": Doctor.query.count(),
        "patients": Patient.query.count(),
        "appointments": Appointment.query.count()
    })

@admin_bp.route('/departments', methods=['GET'])
@jwt_required()
@admin_only
def get_departments():
    depts = Department.query.all()
    return jsonify([{"id": d.id, "name": d.name} for d in depts])

# --- DOCTOR MANAGEMENT ---
@admin_bp.route('/doctors', methods=['GET', 'POST'])
@jwt_required()
@admin_only
def manage_doctors():
    if request.method == 'GET':
        doctors = Doctor.query.all()
        return jsonify([{
            "id": d.id, "username": d.user.username, "specialization": d.specialization,
            "department_id": d.department_id, "department_name": d.dept_info.name if d.dept_info else "None",
            "is_active": d.user.is_active
        } for d in doctors])
        
    if request.method == 'POST':
        data = request.get_json()
        hashed_pw = generate_password_hash(data['password'], method='pbkdf2:sha256')
        new_user = User(username=data['username'], password=hashed_pw, role='doctor')
        db.session.add(new_user)
        db.session.flush()
        new_doctor = Doctor(id=new_user.id, department_id=data['department_id'], specialization=data['specialization'])
        db.session.add(new_doctor)
        db.session.commit()
        doc_email = data.get('email', 'faltuemailhbro@gmail.com')
        
        html_msg = f"""
        <div style="font-family: Arial, sans-serif; padding: 20px; color: #333;">
            <h2 style="color: #198754;">Welcome to the Team, Dr. {data['username']}! 🩺</h2>
            <p>Your Doctor portal account has been successfully created by the hospital administration.</p>
            <p>Your temporary login credentials are:</p>
            <ul>
                <li><b>Username:</b> {data['username']}</li>
                <li><b>Password:</b> {data['password']}</li>
            </ul>
            <p>Please log in to set up your public profile and view your schedule.</p>
        </div>
        """
        
        send_html_email.delay(doc_email, "Welcome to the HMS Team", html_msg)
        return jsonify({"msg": "Doctor added successfully"}), 201

@admin_bp.route('/doctors/<int:doc_id>', methods=['PUT', 'DELETE'])
@jwt_required()
@admin_only
def modify_doctor(doc_id):
    doctor = Doctor.query.get_or_404(doc_id)
    user = User.query.get_or_404(doc_id)
    
    if request.method == 'DELETE':
        db.session.delete(doctor)
        db.session.delete(user)
        db.session.commit()
        return jsonify({"msg": "Doctor deleted permanently"})
        
    if request.method == 'PUT':
        data = request.get_json()
        doctor.specialization = data.get('specialization', doctor.specialization)
        doctor.department_id = data.get('department_id', doctor.department_id)
        if data.get('username'):
            user.username = data['username']
        db.session.commit()
        return jsonify({"msg": "Doctor updated successfully"})

# --- PATIENT MANAGEMENT ---
@admin_bp.route('/patients', methods=['GET'])
@jwt_required()
@admin_only
def get_patients():
    patients = Patient.query.all()
    return jsonify([{
        "id": p.id, "username": p.user.username, "contact": p.contact, 
        "is_active": p.user.is_active
    } for p in patients])

@admin_bp.route('/patients/<int:pat_id>', methods=['PUT', 'DELETE'])
@jwt_required()
@admin_only
def modify_patient(pat_id):
    patient = Patient.query.get_or_404(pat_id)
    user = User.query.get_or_404(pat_id)
    
    if request.method == 'DELETE':
        db.session.delete(patient)
        db.session.delete(user)
        db.session.commit()
        return jsonify({"msg": "Patient deleted permanently"})
        
    if request.method == 'PUT':
        data = request.get_json()
        patient.contact = data.get('contact', patient.contact)
        patient.address = data.get('address', patient.address)
        if data.get('username'):
            user.username = data['username']
        db.session.commit()
        return jsonify({"msg": "Patient updated successfully"})

# --- BLACKLISTING ---
@admin_bp.route('/users/toggle-status/<int:user_id>', methods=['PATCH'])
@jwt_required()
@admin_only
def toggle_user_status(user_id):
    user = User.query.get_or_404(user_id)
    user.is_active = not user.is_active
    db.session.commit()
    return jsonify({"msg": f"User {'activated' if user.is_active else 'blacklisted'}"})


@admin_bp.route('/appointments', methods=['GET'])
@jwt_required()
@admin_only
def get_all_appointments():
    appts = Appointment.query.order_by(Appointment.date.desc()).all()
    result = []
    
    for a in appts:
        doctor = Doctor.query.get(a.doctor_id)
        patient = Patient.query.get(a.patient_id)
        
        result.append({
            "id": a.id, 
            "patient_name": patient.user.username if patient else "Unknown",
            "doctor_name": doctor.user.username if doctor else "Unknown",
            "department": doctor.dept_info.name if doctor and doctor.dept_info else "N/A",
            "date": str(a.date),
            "time": str(a.time),
            "status": a.status
        })
        
    return jsonify(result)


@admin_bp.route('/patients/<int:pat_id>/history', methods=['GET'])
@jwt_required()
@admin_only
def get_patient_history(pat_id):
    appts = Appointment.query.filter_by(patient_id=pat_id, status='Completed').order_by(Appointment.date.desc()).all()
    history = []
    
    for a in appts:
        treatment = Treatment.query.filter_by(appointment_id=a.id).first()
        if treatment:
            doc = Doctor.query.get(a.doctor_id)
            history.append({
                "id": a.id, 
                "date": str(a.date),
                "doctor_name": doc.user.username if doc else "Unknown",
                "diagnosis": treatment.diagnosis, 
                "prescription": treatment.prescription
            })
            
    return jsonify(history)