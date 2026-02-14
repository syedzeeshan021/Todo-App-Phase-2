import uuid
import hashlib
from datetime import datetime, timedelta
from sqlmodel import Session, select
from models import User
from config import settings
from typing import Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def generate_reset_token() -> str:
    """Generate a unique password reset token"""
    token = str(uuid.uuid4())
    # Hash the token before storing in the database for security
    hashed_token = hashlib.sha256(token.encode()).hexdigest()
    return token, hashed_token


def send_password_reset_email(email: str, reset_token: str) -> bool:
    """
    Send password reset email to the user
    In a real application, you would use a proper email service like SendGrid, Mailgun, etc.
    """
    try:
        # For now, we'll simulate sending an email by printing the reset link
        reset_link = f"{settings.BETTER_AUTH_URL}/reset-password?token={reset_token}"
        print(f"Password reset link for {email}: {reset_link}")
        
        # In a real implementation, you would send an actual email:
        # msg = MIMEMultipart()
        # msg['Subject'] = "Password Reset Request"
        # msg['From'] = settings.EMAIL_SENDER
        # msg['To'] = email
        # 
        # body = f"Click the following link to reset your password: {reset_link}"
        # msg.attach(MIMEText(body, 'plain'))
        # 
        # with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
        #     server.starttls()
        #     server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
        #     server.send_message(msg)
        
        return True
    except Exception as e:
        print(f"Error sending password reset email: {e}")
        return False


def request_password_reset(email: str, session: Session) -> bool:
    """Handle password reset request"""
    # Find user by email
    user = session.exec(select(User).where(User.email == email)).first()
    
    if not user:
        # For security, we don't reveal if the email exists or not
        return True
    
    # Generate a reset token
    token, hashed_token = generate_reset_token()
    
    # Set token and expiration (1 hour from now)
    user.password_reset_token = hashed_token
    user.password_reset_expires = datetime.utcnow() + timedelta(hours=1)
    
    # Update the user in the database
    session.add(user)
    session.commit()
    
    # Send password reset email
    return send_password_reset_email(user.email, token)


def reset_user_password(reset_token: str, new_password: str, session: Session) -> bool:
    """Reset user password using the provided token"""
    # Hash the token to compare with stored value
    hashed_token = hashlib.sha256(reset_token.encode()).hexdigest()
    
    # Find user with the matching reset token that hasn't expired
    user = session.exec(
        select(User).where(
            User.password_reset_token == hashed_token,
            User.password_reset_expires > datetime.utcnow()
        )
    ).first()
    
    if not user:
        return False
    
    # Validate new password
    if len(new_password) < 8:
        raise ValueError("Password must be at least 8 characters long")
    
    # Hash the new password
    from passlib.context import CryptContext
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    hashed_new_password = pwd_context.hash(new_password)
    
    # Update user's password
    user.password_hash = hashed_new_password
    # Clear the reset token after successful password reset
    user.password_reset_token = None
    user.password_reset_expires = None
    
    # Update the user in the database
    session.add(user)
    session.commit()
    
    return True