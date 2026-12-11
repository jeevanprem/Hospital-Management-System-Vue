from extensions import celery
from models import Appointment
from datetime import datetime
from tasks.emails import send_html_email

@celery.task(name='tasks.reminders.daily_reminders')
def daily_reminders():
    today = datetime.now().date()
    appts = Appointment.query.filter_by(date=today, status='Booked').all()
    
    for a in appts:
        html_content = f"""
        <div style="font-family: Arial; padding: 20px;">
            <h2 style="color: #0d6efd;">Hospital Visit Reminder</h2>
            <p>Hello <b>{a.patient.user.username}</b>,</p>
            <p>This is a reminder that you have a scheduled visit today at <b>{a.time}</b> with <b>Dr. {a.doctor.user.username}</b>.</p>
            <p>Please arrive 10 minutes early.</p>
        </div>
        """
       
        send_html_email.delay("faltuemailhbro@gmail.com", "Reminder: Appointment Today!", html_content)
        
    return f"Sent {len(appts)} reminders."