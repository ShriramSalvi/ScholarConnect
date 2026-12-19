import time
from datetime import datetime, timedelta
from functools import wraps
from flask import session, flash, redirect, url_for, request
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db

# Cryptographically strong password hashing using salted pbkdf2 / scrypt
def hash_pw(password):
    return generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)

def verify_pw(password, password_hash):
    return check_password_hash(password_hash, password)

def allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

SESSION_TIMEOUT_MINUTES = 30

def check_session_timeout():
    """
    Validates if current logged-in session has expired due to 30-minute inactivity.
    """
    if 'user_id' in session:
        last_activity = session.get('last_activity')
        now = time.time()
        
        if last_activity and (now - last_activity > SESSION_TIMEOUT_MINUTES * 60):
            session.clear()
            flash('Your session has expired due to 30 minutes of inactivity. Please log in again for security.', 'warning')
            return redirect(url_for('auth.login'))
            
        session['last_activity'] = now
        session['session_expires_timestamp'] = int(now + SESSION_TIMEOUT_MINUTES * 60)
    return None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        timeout_res = check_session_timeout()
        if timeout_res:
            return timeout_res
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        timeout_res = check_session_timeout()
        if timeout_res:
            return timeout_res
        if 'user_id' not in session:
            flash('Please log in as a student.', 'warning')
            return redirect(url_for('auth.login'))
        if session.get('role') != 'student':
            flash('Access restricted to students.', 'danger')
            return redirect(url_for('public.index'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        timeout_res = check_session_timeout()
        if timeout_res:
            return timeout_res
        if 'user_id' not in session:
            flash('Please log in with administrator credentials.', 'warning')
            return redirect(url_for('auth.login'))
        if session.get('role') != 'admin':
            flash('Unauthorized access: Administrator rights required.', 'danger')
            return redirect(url_for('public.index'))
        return f(*args, **kwargs)
    return decorated_function

def sync_student_eligibility_notifications(user_id):
    """
    AI Notification Engine: Automatically scans active scholarships for a student profile
    and inserts high-match eligibility alerts (>= 75% match) if not already notified.
    """
    from recommender import evaluate_scholarship_match
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (user_id,))
    profile_row = cursor.fetchone()
    if not profile_row:
        conn.close()
        return
        
    profile = dict(profile_row)
    cursor.execute("SELECT * FROM scholarships WHERE active = 1")
    scholarships = cursor.fetchall()
    
    cursor.execute("SELECT scholarship_id FROM applications WHERE user_id = ?", (user_id,))
    applied_ids = {row['scholarship_id'] for row in cursor.fetchall()}
    
    cursor.execute("SELECT scholarship_id FROM notifications WHERE user_id = ? AND scholarship_id IS NOT NULL", (user_id,))
    notified_ids = {row['scholarship_id'] for row in cursor.fetchall()}
    
    for s in scholarships:
        s_dict = dict(s)
        s_id = s_dict['id']
        
        # If not applied and not previously notified
        if s_id not in applied_ids and s_id not in notified_ids:
            match_res = evaluate_scholarship_match(profile, s_dict)
            if match_res['is_eligible'] and match_res['score'] >= 75:
                title = f"🎉 New Eligible Scholarship ({match_res['score']}% Match!)"
                message = f"Based on your {profile.get('category')} & academic profile, you qualify for '{s_dict['title']}' ({s_dict['award_amount']}). Apply before {s_dict['deadline']}!"
                link = f"/scholarship/{s_dict['slug']}"
                
                cursor.execute("""
                    INSERT INTO notifications (user_id, title, message, link, scholarship_id, is_read)
                    VALUES (?, ?, ?, ?, ?, 0)
                """, (user_id, title, message, link, s_id))
                
    conn.commit()
    conn.close()
