import os
import tempfile
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from xhtml2pdf import pisa
import calendar
from datetime import date

from extensions import celery
from models import Appointment, Doctor, Patient
from tasks.emails import SENDER_EMAIL, SENDER_PASSWORD, SMTP_SERVER, SMTP_PORT

@celery.task
def export_and_email_history(patient_id, recipient_email):
    export_dir = tempfile.gettempdir()
    filepath = os.path.join(export_dir, f'patient_{patient_id}_history.pdf')
    
    appts = Appointment.query.filter_by(patient_id=patient_id, status='Completed').order_by(Appointment.date.desc()).all()
    patient = Patient.query.get(patient_id)
    patient_name = patient.user.username if patient else "Patient"

  
    rows_html = ""
    for a in appts:
        if a.treatment:
            doc = Doctor.query.get(a.doctor_id)
            doc_name = f"Dr. {doc.user.username}" if doc else "Unknown"
            rows_html += f"""
            <tr>
                <td>{a.date}</td>
                <td>{doc_name}</td>
                <td>{a.treatment.diagnosis}</td>
                <td>{a.treatment.prescription}</td>
            </tr>
            """
            
    html_template = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Helvetica, sans-serif; color: #333; }}
            h2 {{ color: #0d6efd; text-align: center; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
            th {{ background-color: #f8f9fa; color: #333; font-weight: bold; }}
        </style>
    </head>
    <body>
        <h2>Medical History Report: {patient_name}</h2>
        <hr>
        <table>
            <thead>
                <tr><th>Date</th><th>Doctor</th><th>Diagnosis</th><th>Prescription</th></tr>
            </thead>
            <tbody>
                {rows_html if rows_html else '<tr><td colspan="4" style="text-align:center;">No records found.</td></tr>'}
            </tbody>
        </table>
    </body>
    </html>
    """

    with open(filepath, "w+b") as result_file:
        pisa.CreatePDF(html_template, dest=result_file)

    msg = MIMEMultipart()
    msg["Subject"] = "Your Medical History Report - HMS"
    msg["From"] = SENDER_EMAIL
    msg["To"] = recipient_email
    msg.attach(MIMEText("Please find your beautifully formatted medical history attached.", "plain"))

    with open(filepath, "rb") as attachment:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(attachment.read())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", f"attachment; filename=Medical_History.pdf")
    msg.attach(part)

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=5)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        server.quit()
        if os.path.exists(filepath): os.remove(filepath)
        return "PDF sent successfully"
    except Exception as e:
        return str(e)
@celery.task
def export_doctor_month_history(doc_id, month, year, recipient_email):
    start_date = date(year, month, 1)
    last_day = calendar.monthrange(year, month)[1]
    end_date = date(year, month, last_day)
    
    month_name = start_date.strftime("%B %Y")
    export_dir = tempfile.gettempdir()
    filepath = os.path.join(export_dir, f'doctor_{doc_id}_{month_name.replace(" ", "_")}.pdf')
    
    doc = Doctor.query.get(doc_id)
    

    appts = Appointment.query.filter(
        Appointment.doctor_id == doc.id,
        Appointment.status == 'Completed',
        Appointment.date >= start_date,
        Appointment.date <= end_date
    ).order_by(Appointment.date.desc()).all()
    

    rows_html = ""
    for a in appts:
        patient_name = a.patient.user.username if a.patient else "Unknown"
        diagnosis = a.treatment.diagnosis if a.treatment else "N/A"
        prescription = a.treatment.prescription if a.treatment else "N/A"
        
        rows_html += f"""
        <tr>
            <td>{a.date.strftime('%d %b %Y')}</td>
            <td>{patient_name}</td>
            <td>{diagnosis}</td>
            <td>{prescription}</td>
        </tr>
        """
        
    html_template = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Helvetica, sans-serif; color: #333; line-height: 1.5; }}
            .header {{ text-align: center; margin-bottom: 25px; border-bottom: 2px solid #198754; padding-bottom: 15px; }}
            h1 {{ color: #198754; margin-bottom: 5px; font-size: 24px; }}
            h3 {{ color: #555; margin-top: 0; font-size: 16px; font-weight: normal; }}
            .stats-box {{ background-color: #f8f9fa; padding: 15px; border-left: 5px solid #198754; margin-bottom: 25px; }}
            .stats-text {{ font-size: 16px; font-weight: bold; color: #146c43; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
            th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; font-size: 13px; }}
            th {{ background-color: #f8f9fa; color: #333; font-weight: bold; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>HOSPITAL MANAGEMENT SYSTEM</h1>
            <h3>Doctor's Monthly Export - {month_name}</h3>
        </div>
        
        <p>Dear <b>Dr. {doc.user.username}</b>,</p>
        <p>This is your requested on-demand medical history export for {month_name}.</p>
        
        <div class="stats-box">
            <span class="stats-text">Total Consultations in {month_name}: {len(appts)}</span>
        </div>
        
        <table>
            <thead>
                <tr>
                    <th style="width: 18%;">Date</th>
                    <th style="width: 22%;">Patient Name</th>
                    <th style="width: 30%;">Diagnosis Given</th>
                    <th style="width: 30%;">Prescription</th>
                </tr>
            </thead>
            <tbody>
                {rows_html if rows_html else '<tr><td colspan="4" style="text-align:center; padding: 20px;">No completed appointments found for this month.</td></tr>'}
            </tbody>
        </table>
    </body>
    </html>
    """


    with open(filepath, "w+b") as result_file:
        pisa.CreatePDF(html_template, dest=result_file)

  
    msg = MIMEMultipart()
    msg["Subject"] = f"Your Exported History: {month_name} - HMS"
    msg["From"] = f"HMS Portal <{SENDER_EMAIL}>"
    msg["To"] = recipient_email
    msg.attach(MIMEText("Your requested monthly history report is attached.", "plain"))

    with open(filepath, "rb") as attachment:
        part = MIMEBase("application", "octet-stream")
        part.set_payload(attachment.read())
    encoders.encode_base64(part)
    part.add_header("Content-Disposition", f"attachment; filename=History_{month_name.replace(' ', '_')}.pdf")
    msg.attach(part)

    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=5)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        server.quit()
        if os.path.exists(filepath): os.remove(filepath)
        return f"Export sent to {recipient_email}"
    except Exception as e:
        return str(e)