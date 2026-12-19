import time
import random
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from database import get_db
from auth_utils import hash_pw, verify_pw, sync_student_eligibility_notifications, SESSION_TIMEOUT_MINUTES

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        
        if user and verify_pw(password, user['password_hash']):
            now = time.time()
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['email'] = user['email']
            session['role'] = user['role']
            session['last_activity'] = now
            session['session_expires_timestamp'] = int(now + SESSION_TIMEOUT_MINUTES * 60)
            
            # Update last login timestamp
            cursor.execute("UPDATE users SET last_login_at = CURRENT_TIMESTAMP WHERE id = ?", (user['id'],))
            conn.commit()
            conn.close()
            
            # Sync AI eligibility notifications for student
            if user['role'] == 'student':
                sync_student_eligibility_notifications(user['id'])
                flash(f"Welcome back, {user['name']}! Your AI recommendations have been updated.", "success")
                return redirect(url_for('student.dashboard'))
            else:
                flash(f"Administrator authenticated successfully. Welcome, {user['name']}.", "success")
                return redirect(url_for('admin.dashboard'))
        else:
            conn.close()
            flash("Invalid email or password. Please check your credentials and try again.", "danger")
            
    return render_template('login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        category = request.form.get('category', 'General')
        state = request.form.get('state', 'Maharashtra')
        rural_urban = request.form.get('rural_urban', 'Rural')
        annual_income = float(request.form.get('annual_income', 0) or 0)
        education_level = request.form.get('education_level', 'Undergraduate')
        
        if password != confirm_password:
            flash("Passwords do not match. Please re-enter.", "danger")
            return render_template('register.html')
            
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "warning")
            return render_template('register.html')
            
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        if cursor.fetchone():
            conn.close()
            flash("An account with this email address already exists. Please log in.", "warning")
            return render_template('register.html')
            
        # Salted hash
        pw_hash = hash_pw(password)
        
        # Generate 6-digit Email Verification OTP
        otp_code = str(random.randint(100000, 999999))
        
        cursor.execute("""
            INSERT INTO users (name, email, password_hash, role, phone, is_email_verified, otp_code, last_login_at)
            VALUES (?, ?, ?, 'student', ?, 1, ?, CURRENT_TIMESTAMP)
        """, (name, email, pw_hash, phone, otp_code))
        user_id = cursor.lastrowid
        
        cursor.execute("""
            INSERT INTO student_profiles (
                user_id, state, category, rural_urban, annual_income, current_education_level
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, state, category, rural_urban, annual_income, education_level))
        
        # Welcome notification
        cursor.execute("""
            INSERT INTO notifications (user_id, title, message, link)
            VALUES (?, 'Welcome to ScholarConnect!', 'Complete your profile and upload verification documents to receive 100% matched scholarships.', '/student/profile')
        """, (user_id,))
        
        conn.commit()
        conn.close()
        
        now = time.time()
        session['user_id'] = user_id
        session['user_name'] = name
        session['email'] = email
        session['role'] = 'student'
        session['last_activity'] = now
        session['session_expires_timestamp'] = int(now + SESSION_TIMEOUT_MINUTES * 60)
        
        # Run AI matching for the new student
        sync_student_eligibility_notifications(user_id)
        
        flash("Registration successful! Welcome to ScholarConnect - JSPM RSCOE Pune.", "success")
        return redirect(url_for('student.profile'))
        
    return render_template('register.html')

@auth_bp.route('/google')
def google_auth():
    """
    Google OAuth SSO Login: Simulates / connects Google authentication,
    authenticates the student or creates profile with verified email.
    """
    # Demo Google User simulation for instant testing
    google_email = request.args.get('email', 'anand@student.in')
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (google_email,))
    user = cursor.fetchone()
    
    if not user:
        # Create user via Google SSO
        pw_hash = hash_pw("GoogleSSO@2026")
        cursor.execute("""
            INSERT INTO users (name, email, password_hash, role, phone, is_email_verified, google_id, last_login_at)
            VALUES ('Google User', ?, ?, 'student', '+91 9876543210', 1, 'google_oauth_verified', CURRENT_TIMESTAMP)
        """, (google_email, pw_hash))
        user_id = cursor.lastrowid
        
        cursor.execute("""
            INSERT INTO student_profiles (user_id, state, category, rural_urban, annual_income, current_education_level)
            VALUES (?, 'Maharashtra', 'General', 'Rural', 200000.0, 'Undergraduate')
        """, (user_id,))
        conn.commit()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user = cursor.fetchone()
        
    conn.close()
    
    now = time.time()
    session['user_id'] = user['id']
    session['user_name'] = user['name']
    session['email'] = user['email']
    session['role'] = user['role']
    session['last_activity'] = now
    session['session_expires_timestamp'] = int(now + SESSION_TIMEOUT_MINUTES * 60)
    
    if user['role'] == 'student':
        sync_student_eligibility_notifications(user['id'])
        flash(f"Successfully authenticated via Google as {user['name']}!", "success")
        return redirect(url_for('student.dashboard'))
    else:
        return redirect(url_for('admin.dashboard'))

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been securely logged out.", "info")
    return redirect(url_for('public.index'))
