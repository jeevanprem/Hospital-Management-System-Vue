
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Appointment, Treatment, Doctor,Patient
from tasks.emails import send_html_email
from tasks.exports import export_doctor_month_history

doctor_bp = Blueprint('doctor', __name__)

@doctor_bp.route('/my-appointments', methods=['GET'])
@jwt_required()
def get_appointments():
    doc_id = get_jwt_identity()

    appts = Appointment.query.filter_by(doctor_id=doc_id).order_by(Appointment.date.desc()).all()
    return jsonify([{
        "id": a.id, 
        "patient_id": a.patient_id, 
        "patient": a.patient.user.username, 
        "date": str(a.date), 
        "time": str(a.time), 
        "status": a.status
    } for a in appts])

@doctor_bp.route('/complete-appointment/<int:appt_id>', methods=['POST'])
@jwt_required()
def complete_appointment(appt_id):
    data = request.get_json()
    appt = Appointment.query.get_or_404(appt_id)
    
    treatment = Treatment(appointment_id=appt_id, diagnosis=data['diagnosis'], 
                          prescription=data['prescription'])
    appt.status = 'Completed'
    db.session.add(treatment)
    db.session.commit()
    return jsonify({"msg": "Treatment recorded"})

@doctor_bp.route('/patients/<int:pat_id>/history', methods=['GET'])
@jwt_required()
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

@doctor_bp.route('/cancel-appointment/<int:appt_id>', methods=['PATCH'])
@jwt_required()
def cancel_appointment(appt_id):
    doc_id = get_jwt_identity()
    
    appt = Appointment.query.filter_by(id=appt_id, doctor_id=doc_id).first_or_404()
    
    if appt.status != 'Booked':
        return jsonify({"msg": "Only booked appointments can be cancelled"}), 400
        
    appt.status = 'Cancelled'
    db.session.commit()
    
    doctor = Doctor.query.get(appt.doctor_id)
    doctor_name = f"Dr. {doctor.user.username}" if doctor else "Unknown Doctor"
    
    patient = Patient.query.get(appt.patient_id)
    patient_name = patient.user.username if patient else "Patient"

    html_msg = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px; color: #333;">
        <h2 style="color: #dc3545;">Appointment Cancelled ❌</h2>
        <p>Dear <b>{patient_name}</b>,</p>
        <p>Appointment has been cancelled by the Doctor. Here are the details of the cancelled slot:</p>
        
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

@doctor_bp.route('/my-history', methods=['GET'])
@jwt_required()
def get_my_treated_patients():
    doc_id = get_jwt_identity()
    appts = Appointment.query.filter_by(doctor_id=doc_id, status='Completed').order_by(Appointment.date.desc()).all()
    
    history = []
    for a in appts:
        if a.treatment:
            history.append({
                "id": a.id, "date": str(a.date), 
                "patient_name": a.patient.user.username,
                "diagnosis": a.treatment.diagnosis, 
                "prescription": a.treatment.prescription
            })
    return jsonify(history)

@doctor_bp.route('/profile', methods=['GET', 'PUT'])
@jwt_required()
def manage_profile():
    doc_id = get_jwt_identity()
    doctor = Doctor.query.get_or_404(doc_id)
    
    if request.method == 'GET':
        return jsonify({
            "name": doctor.user.username,
            "department": doctor.dept_info.name if doctor.dept_info else "General",
            "specialization": doctor.specialization,
            "experience": doctor.experience
        })
        
    data = request.get_json()
    doctor.specialization = data.get('specialization', doctor.specialization)
    
    try:
        doctor.experience = int(data.get('experience', doctor.experience))
    except ValueError:
        pass 
        
    db.session.commit()
    return jsonify({"msg": "Profile card updated successfully!"})

@doctor_bp.route('/export-history', methods=['POST'])
@jwt_required()
def export_history():
    doc_id = get_jwt_identity()
    data = request.get_json()
    

    month_val = data.get('monthPicker') 
    
    if not month_val:
        return jsonify({"msg": "Please select a valid month"}), 400
        
    year, month = map(int, month_val.split('-'))
    

    test_email = "faltuemailhbro@gmail.com" 
    

    export_doctor_month_history.delay(doc_id, month, year, test_email)
    
    return jsonify({"msg": "Export started! The PDF will be emailed to you shortly."}), 202