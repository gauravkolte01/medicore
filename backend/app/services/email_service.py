"""
Email Service Module
Handles sending emails for OTP and password reset functionality.
"""
import smtplib
import random
import string
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from app.core.config import get_settings

# In-memory OTP storage: {email: {"otp": "123456", "expires": datetime}}
otp_storage = {}

settings = get_settings()


def generate_otp(length=6):
    """Generate a random numeric OTP."""
    return ''.join(random.choices(string.digits, k=length))


def store_otp(email: str, otp: str, expiry_minutes: int = 10):
    """Store OTP with expiry time."""
    otp_storage[email.lower()] = {
        "otp": otp,
        "expires": datetime.now() + timedelta(minutes=expiry_minutes)
    }


def verify_otp(email: str, otp: str) -> bool:
    """Verify OTP for given email. Returns True if valid."""
    email = email.lower()
    if email not in otp_storage:
        return False
    
    stored = otp_storage[email]
    if datetime.now() > stored["expires"]:
        # OTP expired, remove it
        del otp_storage[email]
        return False
    
    if stored["otp"] != otp:
        return False
    
    # OTP verified, remove it (single use)
    del otp_storage[email]
    return True


def clear_otp(email: str):
    """Clear OTP for given email."""
    email = email.lower()
    if email in otp_storage:
        del otp_storage[email]


def send_otp_email(to_email: str, otp: str) -> bool:
    """
    Send OTP email to the specified address.
    Returns True if email was sent successfully.
    """
    # Check if SMTP is properly configured (not empty or placeholder values)
    smtp_configured = (
        settings.SMTP_USERNAME 
        and settings.SMTP_PASSWORD 
        and settings.SMTP_USERNAME != "your-email@gmail.com"
        and settings.SMTP_PASSWORD != "your-app-password"
    )
    
    if not smtp_configured:
        # SMTP not configured - return False so the user knows to configure it
        print("Warning: SMTP not configured. Please update .env with valid email credentials.")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "MediCore - Password Reset OTP"
        msg["From"] = settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME
        msg["To"] = to_email
        
        # Plain text version
        text = f"""
MediCore Password Reset

Your OTP for password reset is: {otp}

This code will expire in 10 minutes.

If you did not request this password reset, please ignore this email.

Best regards,
MediCore Pharmacy Management System
"""
        
        # HTML version
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
        .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
        .otp-box {{ background: white; border: 2px dashed #667eea; padding: 20px; text-align: center; margin: 20px 0; border-radius: 10px; }}
        .otp-code {{ font-size: 32px; font-weight: bold; color: #667eea; letter-spacing: 5px; }}
        .footer {{ text-align: center; margin-top: 20px; color: #888; font-size: 12px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💊 MediCore</h1>
            <p>Password Reset Request</p>
        </div>
        <div class="content">
            <p>Hello,</p>
            <p>We received a request to reset your password. Please use the following OTP to proceed:</p>
            <div class="otp-box">
                <div class="otp-code">{otp}</div>
                <p style="margin-top: 10px; color: #888;">Valid for 10 minutes</p>
            </div>
            <p>If you did not request this password reset, please ignore this email or contact support.</p>
        </div>
        <div class="footer">
            <p>MediCore Pharmacy Management System</p>
        </div>
    </div>
</body>
</html>
"""
        
        msg.attach(MIMEText(text, "plain"))
        msg.attach(MIMEText(html, "html"))
        
        # Send email
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME, to_email, msg.as_string())
        
        return True
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False


def send_account_verification_email(to_email: str, otp: str, employee_name: str = "") -> bool:
    """
    Send account verification OTP email for new user creation.
    Returns True if email was sent successfully.
    """
    # Check if SMTP is properly configured
    smtp_configured = (
        settings.SMTP_USERNAME 
        and settings.SMTP_PASSWORD 
        and settings.SMTP_USERNAME != "your-email@gmail.com"
        and settings.SMTP_PASSWORD != "your-app-password"
    )
    
    if not smtp_configured:
        print("Warning: SMTP not configured. Please update .env with valid email credentials.")
        return False
    
    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = "MediCore - Verify Your Email for Account Creation"
        msg["From"] = settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME
        msg["To"] = to_email
        
        greeting = f"Hello {employee_name}," if employee_name else "Hello,"
        
        # Plain text version
        text = f"""
MediCore Account Verification

{greeting}

Your account is being created in the MediCore Pharmacy Management System.

Your verification code is: {otp}

This code will expire in 10 minutes.

Please share this code with your administrator to complete the account setup.

Best regards,
MediCore Pharmacy Management System
"""
        
        # HTML version
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
        .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
        .header {{ background: linear-gradient(135deg, #00d9ff 0%, #00ff88 100%); color: #0f0f1a; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
        .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
        .otp-box {{ background: white; border: 2px dashed #00d9ff; padding: 20px; text-align: center; margin: 20px 0; border-radius: 10px; }}
        .otp-code {{ font-size: 32px; font-weight: bold; color: #00d9ff; letter-spacing: 5px; }}
        .footer {{ text-align: center; margin-top: 20px; color: #888; font-size: 12px; }}
        .welcome {{ background: rgba(0, 217, 255, 0.1); padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>💊 MediCore</h1>
            <p>Welcome! Verify Your Email</p>
        </div>
        <div class="content">
            <p>{greeting}</p>
            <div class="welcome">
                <p>🎉 <strong>Great news!</strong> Your account is being created in the MediCore Pharmacy Management System.</p>
            </div>
            <p>To complete your account setup, please share this verification code with your administrator:</p>
            <div class="otp-box">
                <div class="otp-code">{otp}</div>
                <p style="margin-top: 10px; color: #888;">Valid for 10 minutes</p>
            </div>
            <p>Once verified, you'll be able to log in and start using the system.</p>
        </div>
        <div class="footer">
            <p>MediCore Pharmacy Management System</p>
        </div>
    </div>
</body>
</html>
"""
        
        msg.attach(MIMEText(text, "plain"))
        msg.attach(MIMEText(html, "html"))
        
        # Send email
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_FROM_EMAIL or settings.SMTP_USERNAME, to_email, msg.as_string())
        
        return True
        
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
