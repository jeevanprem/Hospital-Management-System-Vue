import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from extensions import celery

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "kunalkumar143421@gmail.com" 
SENDER_PASSWORD = "rqzm slgc mxht dykx" 

@celery.task
def send_html_email(recipient_email, subject, html_content):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = f"HMS Portal <{SENDER_EMAIL}>"
    msg["To"] = recipient_email


    msg.attach(MIMEText(html_content, "html"))
  
    try:
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=5)
        server.starttls() 
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.sendmail(SENDER_EMAIL, recipient_email, msg.as_string())
        server.quit()
        return f"Success: Email sent to {recipient_email}"
    except Exception as e:
        return f"Failed to send email: {str(e)}"