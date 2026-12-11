from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db, cache
from models import Doctor, Appointment, Department, Patient, Treatment, User
from datetime import datetime
from tasks.exports import export_and_email_history
from tasks.emails import send_html_email

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/profile', methods=['GET', 'PUT'])
@jwt_required()
def manage_profile():
    p_id = get_jwt_identity()
    patient = Patient.query.get_or_404(p_id)
    
    if request.method == 'GET':
        return jsonify({"contact": patient.contact, "address": patient.address})
    
    data = request.get_json()
    patient.contact = data.get('contact', patient.contact)
    patient.address = data.get('address', patient.address)
    db.session.commit()
    return jsonify({"msg": "Profile updated successfully"})

@patient_bp.route('/search-doctors', methods=['GET'])
def search():
    query = request.args.get('q', '')
    
    if query:
        search_term = f"%{query}%"
        
        doctors = Doctor.query.join(User).outerjoin(Department).filter(
            (Doctor.specialization.ilike(search_term)) | 
            (Department.name.ilike(search_term)) |
            (User.username.ilike(search_term))
        ).all()
    else:
       
        doctors = Doctor.query.all()
        
    return jsonify([{
        "id": d.id, 
        "name": d.user.username, 
        "spec": d.specialization,
        "dept": d.dept_info.name if d.dept_info else "General",
        "experience": getattr(d, 'experience', 0) 
    } for d in doctors])

@patient_bp.route('/doctor-schedule/<int:doc_id>', methods=['GET'])
@jwt_required()
def get_doctor_schedule(doc_id):
    today = datetime.now().date()
    appts = Appointment.query.filter(
        Appointment.doctor_id == doc_id,
        Appointment.status == 'Booked',
        Appointment.date >= today
    ).all()

    return jsonify([{
        "date": str(a.date),
        "time": str(a.time) 
    } for a in appts])

@patient_bp.route('/book', methods=['POST'])
@jwt_required()
def book():
    data = request.get_json()
    p_id = get_jwt_identity()
    
    time_str = data['time']
    time_obj = datetime.strptime(time_str, '%H:%M:%S').time() if len(time_str) > 5 else datetime.strptime(time_str, '%H:%M').time()
    date_obj = datetime.strptime(data['date'], '%Y-%m-%d').date()
    
    existing = Appointment.query.filter_by(
        doctor_id=data['doctor_id'], date=date_obj, time=time_obj, status='Booked'
    ).first()
    if existing:
        
        return jsonify({"msg": "Doctor is already booked for this slot"}), 400

    new_appt = Appointment(patient_id=p_id, doctor_id=data['doctor_id'], 
                           date=date_obj, time=time_obj, status='Booked')
    db.session.add(new_appt)
    db.session.commit()

    doctor = Doctor.query.get(data['doctor_id'])
    doctor_name = f"Dr. {doctor.user.username}" if doctor else "Unknown Doctor"
    
    patient = Patient.query.get(p_id)
    patient_name = patient.user.username if patient else "Patient"

    html_msg = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px; color: #333;">
        <h2 style="color: #198754;">Appointment Confirmed! ✅</h2>
        <p>Dear <b>{patient_name}</b>,</p>
        <p>Your appointment has been successfully booked. Here are your details:</p>
        
        <table style="width: 100%; max-width: 400px; border-collapse: collapse; margin-top: 15px; background-color: #f8f9fa;">
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Doctor:</b></td>
                <td style="padding: 10px; border: 1px solid #ddd;">{doctor_name}</td>
            </tr>
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Date:</b></td>
                <td style="padding: 10px; border: 1px solid #ddd;">{date_obj.strftime('%A, %B %d, %Y')}</td>
            </tr>
            <tr>
                <td style="padding: 10px; border: 1px solid #ddd;"><b>Time Slot:</b></td>
                <td style="padding: 10px; border: 1px solid #ddd;">{time_obj.strftime('%I:%M %p')}</td>
            </tr>
        </table>
        
        <p style="margin-top: 20px;">Please arrive 10 minutes early. If you need to cancel, you can do so from your dashboard.</p>
        <p>Best Regards,<br><b>Hospital Management System</b></p>
    </div>
    """

    send_html_email.delay("faltuemailhbro@gmail.com", "Appointment Confirmed - HMS", html_msg)
    
    return jsonify({"msg": "Appointment booked"}), 201

@patient_bp.route('/appointments', methods=['GET'])
@jwt_required()
def get_my_appointments():
    p_id = get_jwt_identity()
    appts = Appointment.query.filter_by(patient_id=p_id).order_by(Appointment.date.desc()).all()
    
    result = []
    for a in appts:
        doc = Doctor.query.get(a.doctor_id)
        result.append({
            "id": a.id, 
            "doctor_name": doc.user.username if doc else "Unknown",
            "date": str(a.date), "time": str(a.time), "status": a.status
        })
    return jsonify(result)

@patient_bp.route('/cancel-appointment/<int:appt_id>', methods=['PATCH'])
@jwt_required()
def cancel_appointment(appt_id):
    p_id = get_jwt_identity()
    appt = Appointment.query.filter_by(id=appt_id, patient_id=p_id).first_or_404()
    
    if appt.status != 'Booked':
        return jsonify({"msg": "Only booked appointments can be cancelled"}), 400
        
    appt.status = 'Cancelled'
    db.session.commit()
    

    doctor = Doctor.query.get(appt.doctor_id)
    doctor_name = f"Dr. {doctor.user.username}" if doctor else "Unknown Doctor"
    
    patient = Patient.query.get(appt.patient_id)
    patient_name = patient.user.username if patient else "Patient"

#--- Beautiful HTML Cancellation Email ---
    html_msg = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px; color: #333;">
        <h2 style="color: #dc3545;">Appointment Cancelled ❌</h2>
        <p>Dear <b>{patient_name}</b>,</p>
        <p>Your appointment has been successfully cancelled. Here are the details of the cancelled slot:</p>
        
        <ul style="line-height: 1.6;">
            <li><b>Doctor:</b> {doctor_name}</li>
            <li><b>Date:</b> {appt.date.strftime('%B %d, %Y')}</li>
            <li><b>Time:</b> {appt.time.strftime('%I:%M %p')}</li>
        </ul>
        
        <p style="margin-top: 20px;">If this was a mistake, please log into your dashboard to book a new time slot.</p>
        <p>Best Regards,<br><b>Hospital Management System</b></p>
    </div>
    """
    
    send_html_email.delay("faltuemailhbro@gmail.com", "Appointment Cancelled - HMS", html_msg)
    
    return jsonify({"msg": "Appointment cancelled successfully"})

@patient_bp.route('/history', methods=['GET'])
@jwt_required()
def get_my_history():
    p_id = get_jwt_identity()
    appts = Appointment.query.filter_by(patient_id=p_id, status='Completed').order_by(Appointment.date.desc()).all()
    
    history = []
    for a in appts:
        treatment = Treatment.query.filter_by(appointment_id=a.id).first()
        if treatment:
            doc = Doctor.query.get(a.doctor_id)
            history.append({
                "id": a.id, "date": str(a.date), 
                "doctor_name": doc.user.username if doc else "Unknown",
                "diagnosis": treatment.diagnosis, "prescription": treatment.prescription
            })
    return jsonify(history)


@patient_bp.route('/export-csv', methods=['POST'])
@jwt_required()
def trigger_export():
    p_id = get_jwt_identity()
    
   
    test_email = "faltuemailhbro@gmail.com" 
    

    export_and_email_history.delay(p_id, test_email)

    return jsonify({"msg": "Export started! Your PDF will arrive in your email shortly."}), 202