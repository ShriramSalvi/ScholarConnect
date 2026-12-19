import os
import random
import string
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, current_app, abort, jsonify
from database import get_db
from auth_utils import student_required, allowed_file, sync_student_eligibility_notifications
from recommender import get_recommendations_for_student

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@student_required
def dashboard():
    # Sync new eligible scholarships for the logged-in student
    sync_student_eligibility_notifications(session['user_id'])
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (session['user_id'],))
    profile = cursor.fetchone()
    
    completeness = 0
    if profile:
        fields = [
            profile['prn_no'], profile['college_name'], profile['dob'], profile['gender'],
            profile['state'], profile['district'], profile['category'], profile['annual_income'],
            profile['current_education_level'], profile['marks_10th'], profile['marks_12th'] or profile['marks_diploma'],
            profile['bank_account_no'], profile['bank_ifsc']
        ]
        filled = sum(1 for f in fields if f)
        completeness = int((filled / len(fields)) * 100)
        
    cursor.execute("SELECT * FROM documents WHERE user_id = ?", (session['user_id'],))
    documents = cursor.fetchall()
    
    cursor.execute("""
        SELECT a.*, s.title, s.provider, s.award_amount, s.deadline, s.slug
        FROM applications a
        JOIN scholarships s ON a.scholarship_id = s.id
        WHERE a.user_id = ?
        ORDER BY a.applied_at DESC
    """, (session['user_id'],))
    applications = cursor.fetchall()
    
    cursor.execute("SELECT * FROM scholarships WHERE active = 1")
    all_scholarships = cursor.fetchall()
    recommendations = []
    if profile:
        recommendations = get_recommendations_for_student(dict(profile), all_scholarships)[:4]
        
    conn.close()
    return render_template(
        'student/dashboard.html',
        profile=profile,
        completeness=completeness,
        documents=documents,
        applications=applications,
        recommendations=recommendations
    )

@student_bp.route('/profile', methods=['GET', 'POST'])
@student_required
def profile():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        prn_no = request.form.get('prn_no', '').strip()
        college_name = request.form.get('college_name', '').strip()
        dob = request.form.get('dob', '').strip()
        gender = request.form.get('gender', 'Male')
        state = request.form.get('state', 'Maharashtra')
        district = request.form.get('district', '').strip()
        rural_urban = request.form.get('rural_urban', 'Rural')
        category = request.form.get('category', 'General')
        annual_income = float(request.form.get('annual_income', 0) or 0)
        current_education_level = request.form.get('current_education_level', 'Undergraduate')
        course_branch = request.form.get('course_branch', '').strip()
        current_year_sem = request.form.get('current_year_sem', '').strip()
        marks_10th = float(request.form.get('marks_10th', 0) or 0)
        marks_12th = float(request.form.get('marks_12th', 0) or 0)
        marks_diploma = float(request.form.get('marks_diploma', 0) or 0)
        marks_current = float(request.form.get('marks_current', 0) or 0)
        is_first_gen = 1 if request.form.get('is_first_gen_learner') else 0
        has_disability = 1 if request.form.get('has_disability') else 0
        bank_account_no = request.form.get('bank_account_no', '').strip()
        bank_ifsc = request.form.get('bank_ifsc', '').strip().upper()
        bank_name = request.form.get('bank_name', '').strip()
        bank_holder_name = request.form.get('bank_holder_name', '').strip()
        
        cursor.execute("UPDATE users SET name = ?, phone = ? WHERE id = ?", (name, phone, session['user_id']))
        
        cursor.execute("""
            INSERT OR REPLACE INTO student_profiles (
                user_id, prn_no, college_name, dob, gender, state, district, rural_urban,
                category, annual_income, current_education_level, course_branch, current_year_sem,
                marks_10th, marks_12th, marks_diploma, marks_current, is_first_gen_learner, has_disability,
                bank_account_no, bank_ifsc, bank_name, bank_holder_name, updated_at
            ) VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?,
                ?, ?, ?, ?, ?, ?,
                ?, ?, ?, ?, CURRENT_TIMESTAMP
            )
        """, (
            session['user_id'], prn_no, college_name, dob, gender, state, district, rural_urban,
            category, annual_income, current_education_level, course_branch, current_year_sem,
            marks_10th, marks_12th, marks_diploma, marks_current, is_first_gen, has_disability,
            bank_account_no, bank_ifsc, bank_name, bank_holder_name
        ))
        
        conn.commit()
        session['user_name'] = name
        
        # Trigger fresh AI matching
        sync_student_eligibility_notifications(session['user_id'])
        
        flash("Profile updated successfully! AI recommendations and eligibility alerts recalculated.", "success")
        return redirect(url_for('student.profile'))
        
    cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (session['user_id'],))
    profile = cursor.fetchone()
    conn.close()
    return render_template('student/profile.html', profile=profile)

@student_bp.route('/documents', methods=['GET', 'POST'])
@student_required
def documents():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        doc_type = request.form.get('doc_type')
        if 'file' not in request.files:
            flash('No file selected for upload.', 'danger')
            return redirect(url_for('student.documents'))
            
        file = request.files['file']
        if file.filename == '':
            flash('No file selected.', 'warning')
            return redirect(url_for('student.documents'))
            
        if file and allowed_file(file.filename, current_app.config['ALLOWED_EXTENSIONS']):
            orig_name = file.filename
            ext = orig_name.rsplit('.', 1)[1].lower()
            safe_name = f"doc_u{session['user_id']}_{doc_type}_{int(datetime.now().timestamp())}.{ext}"
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], safe_name)
            file.save(file_path)
            
            cursor.execute("""
                INSERT INTO documents (user_id, doc_type, file_name, file_path, original_name, status)
                VALUES (?, ?, ?, ?, ?, 'Uploaded')
            """, (session['user_id'], doc_type, safe_name, file_path, orig_name))
            conn.commit()
            flash(f"Document '{orig_name}' uploaded successfully and queued for verification.", "success")
        else:
            flash("Allowed file formats: PDF, PNG, JPG, JPEG, WEBP (Max 16MB)", "danger")
            
        return redirect(url_for('student.documents'))
        
    cursor.execute("SELECT * FROM documents WHERE user_id = ? ORDER BY upload_date DESC", (session['user_id'],))
    docs = cursor.fetchall()
    conn.close()
    return render_template('student/documents.html', documents=docs)

@student_bp.route('/recommendations')
@student_required
def recommendations():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (session['user_id'],))
    profile = cursor.fetchone()
    
    cursor.execute("SELECT * FROM scholarships WHERE active = 1")
    scholarships = cursor.fetchall()
    
    cursor.execute("SELECT scholarship_id FROM applications WHERE user_id = ?", (session['user_id'],))
    applied_ids = [row['scholarship_id'] for row in cursor.fetchall()]
    
    recs = []
    if profile:
        recs = get_recommendations_for_student(dict(profile), scholarships)
        
    conn.close()
    return render_template(
        'student/recommendations.html',
        profile=profile,
        recommendations=recs,
        applied_ids=applied_ids
    )

@student_bp.route('/apply/<int:scholarship_id>', methods=['GET', 'POST'])
@student_required
def apply(scholarship_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM scholarships WHERE id = ? AND active = 1", (scholarship_id,))
    scholarship = cursor.fetchone()
    if not scholarship:
        conn.close()
        flash("Scholarship not found or expired.", "danger")
        return redirect(url_for('public.scholarship_list'))
        
    cursor.execute("SELECT * FROM applications WHERE user_id = ? AND scholarship_id = ?", (session['user_id'], scholarship_id))
    existing = cursor.fetchone()
    if existing:
        conn.close()
        flash(f"You have already applied for this scholarship (Application ID: {existing['app_code']}).", "info")
        return redirect(url_for('student.my_applications'))
        
    cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (session['user_id'],))
    profile = cursor.fetchone()
    
    cursor.execute("SELECT * FROM documents WHERE user_id = ?", (session['user_id'],))
    docs = cursor.fetchall()
    
    if request.method == 'POST':
        declaration = request.form.get('declaration')
        if not declaration:
            flash("Please accept the declaration before submitting.", "warning")
            return render_template('student/apply.html', scholarship=scholarship, profile=profile, documents=docs)
            
        rand_digits = ''.join(random.choices(string.digits, k=4))
        app_code = f"APP-{datetime.now().year}-{rand_digits}"
        
        dbt_acc = profile['bank_account_no'] if profile else ''
        dbt_ifsc = profile['bank_ifsc'] if profile else ''
        
        cursor.execute("""
            INSERT INTO applications (
                app_code, user_id, scholarship_id, status, applied_at,
                payment_mode, dbt_account_no, dbt_ifsc
            ) VALUES (?, ?, ?, 'SUBMITTED', CURRENT_TIMESTAMP, 'Direct Benefit Transfer (DBT)', ?, ?)
        """, (app_code, session['user_id'], scholarship_id, dbt_acc, dbt_ifsc))
        
        cursor.execute("""
            INSERT INTO notifications (user_id, title, message, link, scholarship_id)
            VALUES (?, 'Application Submitted Successfully', ?, '/student/my-applications', ?)
        """, (session['user_id'], f"Your application {app_code} for {scholarship['title']} has been submitted and is under verification.", scholarship_id))
        
        conn.commit()
        conn.close()
        
        flash(f"Application {app_code} submitted successfully! You can track its live progress below.", "success")
        return redirect(url_for('student.my_applications'))
        
    conn.close()
    return render_template('student/apply.html', scholarship=scholarship, profile=profile, documents=docs)

@student_bp.route('/my-applications')
@student_required
def my_applications():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*, s.title, s.provider, s.provider_type, s.award_amount, s.deadline, s.slug
        FROM applications a
        JOIN scholarships s ON a.scholarship_id = s.id
        WHERE a.user_id = ?
        ORDER BY a.applied_at DESC
    """, (session['user_id'],))
    applications = cursor.fetchall()
    conn.close()
    return render_template('student/my_applications.html', applications=applications)

@student_bp.route('/application/<app_code>/receipt')
@student_required
def view_receipt(app_code):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT a.*, s.title as scholarship_title, s.provider, s.award_amount, s.award_period,
               u.name as student_name, u.email as student_email, u.phone as student_phone,
               p.prn_no, p.college_name, p.category, p.state, p.bank_name, p.bank_account_no, p.bank_ifsc
        FROM applications a
        JOIN scholarships s ON a.scholarship_id = s.id
        JOIN users u ON a.user_id = u.id
        LEFT JOIN student_profiles p ON u.id = p.user_id
        WHERE a.app_code = ? AND a.user_id = ?
    """, (app_code, session['user_id']))
    app_data = cursor.fetchone()
    conn.close()
    
    if not app_data:
        abort(404)
        
    return render_template('student/receipt.html', app_data=app_data)

@student_bp.route('/notifications/read-all', methods=['POST'])
@student_required
def mark_all_notifications_read():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE notifications SET is_read = 1 WHERE user_id = ?", (session['user_id'],))
    conn.commit()
    conn.close()
    return jsonify({'status': 'success'})
