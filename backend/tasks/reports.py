import os
import tempfile
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from xhtml2pdf import pisa
from datetime import datetime, timedelta

from extensions import celery
from models import Appointment, Doctor
from tasks.emails import SENDER_EMAIL, SENDER_PASSWORD, SMTP_SERVER, SMTP_PORT

@celery.task(name='tasks.reports.monthly_report')
def monthly_report():
    export_dir = tempfile.gettempdir()
    
    
    today = datetime.now()
    first_day_this_month = today.replace(day=1)
    last_day_last_month = first_day_this_month - timedelta(days=1)
    first_day_last_month = last_day_last_month.replace(day=1)
    
    month_name = last_day_last_month.strftime("%B %Y")
    
    
    doctors = Doctor.query.all()
    for doc in doctors:
        
        appts = Appointment.query.filter(
            Appointment.doctor_id == doc.id,
            Appointment.status == 'Completed',
            Appointment.date >= first_day_last_month.date(),
            Appointment.date <= last_day_last_month.date()
        ).all()
        
        filepath = os.path.join(export_dir, f'doctor_{doc.id}_report.pdf')
        
      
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
                .header {{ text-align: center; margin-bottom: 25px; border-bottom: 2px solid #0d6efd; padding-bottom: 15px; }}
                h1 {{ color: #0d6efd; margin-bottom: 5px; font-size: 24px; }}
                h3 {{ color: #555; margin-top: 0; font-size: 16px; font-weight: normal; }}
                .stats-box {{ background-color: #f0f7ff; padding: 15px; border-left: 5px solid #0d6efd; margin-bottom: 25px; }}
                .stats-text {{ font-size: 16px; font-weight: bold; color: #0043a8; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; font-size: 13px; }}
                th {{ background-color: #f8f9fa; color: #333; font-weight: bold; text-transform: uppercase; }}
                .footer {{ text-align: center; margin-top: 40px; font-size: 11px; color: #999; border-top: 1px solid #eee; padding-top: 10px; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>HOSPITAL MANAGEMENT SYSTEM</h1>
                <h3>Official Monthly Activity Report - {month_name}</h3>
            </div>
            
            <p>Dear <b>Dr. {doc.user.username}</b>,</p>
            <p>Please find the summary of your clinical activities and patient consultations for the month of {month_name} detailed below.</p>
            
            <div class="stats-box">
                <span class="stats-text">Total Patients Successfully Treated: {len(appts)}</span>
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
                    {rows_html if rows_html else '<tr><td colspan="4" style="text-align:center; padding: 20px;">No completed appointments recorded for this month.</td></tr>'}
                </tbody>
            </table>
            
            <div class="footer">
                This is an automatically generated system report from the HMS Administration Portal. Please do not reply to this email.
            </div>
        </body>
        </html>
        """

       
        with open(filepath, "w+b") as result_file:
            pisa.CreatePDF(html_template, dest=result_file)

        
        recipient_email = "faltuemailhbro@gmail.com" 
        
        msg = MIMEMultipart()
        msg["Subject"] = f"Your Activity Report: {month_name} - HMS"
        msg["From"] = f"HMS Admin <{SENDER_EMAIL}>"
        msg["To"] = recipient_email
        
        body = f"Hello Dr. {doc.user.username},\n\nYour official monthly clinical activity report for {month_name} has been generated.\n\nPlease find the PDF document attached to this email.\n\nBest Regards,\nHospital Administration"
        msg.attach(MIMEText(body, "plain"))

    
        with open(filepath, "rb") as attachment:
            part = MIMEBase("application", "octet-stream")
            part.set_payload(attachment.read())
        encoders.encode_base64(part)
        file_name = f"Activity_Report_{month_name.replace(' ', '_')}.pdf"
        part.add_header("Content-Disposition", f"attachment; filename={file_name}")
        msg.attach(part)

    
        try:
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
            server.quit()
            
    
            if os.path.exists(filepath):
                os.remove(filepath)
                
        except Exception as e:
            print(f"Failed to send email to Dr. {doc.user.username}: {str(e)}")
            
    return "Monthly reports dispatched as PDFs."