import random
from flask import Blueprint, render_template, request, redirect, url_for, session, flash, abort
from database import get_db
from auth_utils import admin_required
from recommender import evaluate_scholarship_match

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) as cnt FROM applications")
    total_apps = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COUNT(*) as cnt FROM applications WHERE status = 'SUBMITTED'")
    submitted_apps = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COUNT(*) as cnt FROM applications WHERE status = 'UNDER_VERIFICATION'")
    under_review_apps = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COUNT(*) as cnt FROM applications WHERE status = 'APPROVED'")
    approved_apps = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COUNT(*) as cnt FROM applications WHERE status = 'DISBURSED'")
    disbursed_apps = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COUNT(*) as cnt FROM applications WHERE status = 'REJECTED'")
    rejected_apps = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COALESCE(SUM(disbursed_amount), 0) as total FROM applications WHERE status = 'DISBURSED'")
    total_funds_disbursed = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as cnt FROM users WHERE role = 'student'")
    total_students = cursor.fetchone()['cnt']
    
    cursor.execute("""
        SELECT a.*, u.name as student_name, u.email as student_email, s.title as scholarship_title,
               p.rural_urban, p.category, p.annual_income, p.marks_current
        FROM applications a
        JOIN users u ON a.user_id = u.id
        JOIN scholarships s ON a.scholarship_id = s.id
        LEFT JOIN student_profiles p ON u.id = p.user_id
        ORDER BY a.applied_at DESC
        LIMIT 8
    """)
    recent_applications = cursor.fetchall()
    
    cursor.execute("""
        SELECT p.category, COUNT(a.id) as count
        FROM applications a
        JOIN student_profiles p ON a.user_id = p.user_id
        GROUP BY p.category
    """)
    category_stats = cursor.fetchall()
    
    conn.close()
    return render_template(
        'admin/dashboard.html',
        total_apps=total_apps,
        submitted_apps=submitted_apps,
        under_review_apps=under_review_apps,
        approved_apps=approved_apps,
        disbursed_apps=disbursed_apps,
        rejected_apps=rejected_apps,
        total_funds_disbursed=total_funds_disbursed,
        total_students=total_students,
        recent_applications=recent_applications,
        category_stats=category_stats
    )

@admin_bp.route('/users')
@admin_required
def registered_users():
    filter_type = request.args.get('filter', 'all')
    search_query = request.args.get('q', '').strip()
    
    conn = get_db()
    cursor = conn.cursor()
    
    sql = """
        SELECT u.id, u.name, u.email, u.phone, u.role, u.is_email_verified, u.created_at, u.last_login_at,
               p.prn_no, p.college_name, p.category, p.rural_urban, p.annual_income,
               p.current_education_level, p.course_branch, p.marks_current,
               (SELECT COUNT(*) FROM applications WHERE user_id = u.id) as total_applications,
               (SELECT COUNT(*) FROM applications WHERE user_id = u.id AND status IN ('APPROVED', 'DISBURSED')) as successful_applications,
               (SELECT COALESCE(SUM(disbursed_amount), 0) FROM applications WHERE user_id = u.id AND status = 'DISBURSED') as total_awarded_amount,
               (SELECT COUNT(*) FROM documents WHERE user_id = u.id) as total_documents
        FROM users u
        LEFT JOIN student_profiles p ON u.id = p.user_id
        WHERE u.role = 'student'
    """
    params = []
    
    if search_query:
        sql += " AND (u.name LIKE ? OR u.email LIKE ? OR p.prn_no LIKE ? OR p.college_name LIKE ?)"
        term = f"%{search_query}%"
        params.extend([term, term, term, term])
        
    if filter_type == 'applied':
        sql += " AND (SELECT COUNT(*) FROM applications WHERE user_id = u.id) > 0"
    elif filter_type == 'awarded':
        sql += " AND (SELECT COUNT(*) FROM applications WHERE user_id = u.id AND status IN ('APPROVED', 'DISBURSED')) > 0"
    elif filter_type == 'no_docs':
        sql += " AND (SELECT COUNT(*) FROM documents WHERE user_id = u.id) = 0"
        
    sql += " ORDER BY u.created_at DESC"
    cursor.execute(sql, params)
    users_list = cursor.fetchall()
    
    # Quick statistics
    cursor.execute("SELECT COUNT(*) as cnt FROM users WHERE role = 'student'")
    total_registered = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COUNT(DISTINCT user_id) as cnt FROM applications")
    total_applicants = cursor.fetchone()['cnt']
    
    cursor.execute("SELECT COUNT(DISTINCT user_id) as cnt FROM applications WHERE status IN ('APPROVED', 'DISBURSED')")
    total_awardees = cursor.fetchone()['cnt']
    
    conn.close()
    return render_template(
        'admin/users.html',
        users=users_list,
        filter_type=filter_type,
        search_query=search_query,
        total_registered=total_registered,
        total_applicants=total_applicants,
        total_awardees=total_awardees
    )

@admin_bp.route('/applications')
@admin_required
def applications():
    status_filter = request.args.get('status', '')
    search = request.args.get('q', '').strip()
    
    conn = get_db()
    cursor = conn.cursor()
    
    sql = """
        SELECT a.*, u.name as student_name, u.email as student_email, u.phone as student_phone,
               s.title as scholarship_title, s.award_amount, s.award_amount_num,
               p.prn_no, p.college_name, p.category, p.rural_urban, p.annual_income, p.marks_current
        FROM applications a
        JOIN users u ON a.user_id = u.id
        JOIN scholarships s ON a.scholarship_id = s.id
        LEFT JOIN student_profiles p ON u.id = p.user_id
        WHERE 1=1
    """
    params = []
    
    if status_filter:
        sql += " AND a.status = ?"
        params.append(status_filter)
    if search:
        sql += " AND (a.app_code LIKE ? OR u.name LIKE ? OR u.email LIKE ? OR s.title LIKE ?)"
        term = f"%{search}%"
        params.extend([term, term, term, term])
        
    sql += " ORDER BY a.applied_at DESC"
    cursor.execute(sql, params)
    apps = cursor.fetchall()
    conn.close()
    
    return render_template(
        'admin/applications.html',
        applications=apps,
        selected_status=status_filter,
        search=search
    )

@admin_bp.route('/application/<int:app_id>', methods=['GET', 'POST'])
@admin_required
def application_detail(app_id):
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT a.*, u.name as student_name, u.email as student_email, u.phone as student_phone,
               s.title as scholarship_title, s.provider, s.award_amount, s.award_amount_num,
               s.min_percentage, s.max_annual_income, s.eligible_categories, s.required_docs,
               p.prn_no, p.college_name, p.dob, p.gender, p.state, p.district, p.rural_urban,
               p.category, p.annual_income, p.current_education_level, p.course_branch,
               p.current_year_sem, p.marks_10th, p.marks_12th, p.marks_diploma, p.marks_current,
               p.is_first_gen_learner, p.has_disability, p.bank_account_no, p.bank_ifsc,
               p.bank_name, p.bank_holder_name
        FROM applications a
        JOIN users u ON a.user_id = u.id
        JOIN scholarships s ON a.scholarship_id = s.id
        LEFT JOIN student_profiles p ON u.id = p.user_id
        WHERE a.id = ?
    """, (app_id,))
    app_data = cursor.fetchone()
    
    if not app_data:
        conn.close()
        abort(404)
        
    if request.method == 'POST':
        action = request.form.get('action')
        remarks = request.form.get('remarks', '').strip()
        
        new_status = app_data['status']
        if action == 'verify':
            new_status = 'UNDER_VERIFICATION'
            msg = "Your application is under formal document verification."
        elif action == 'approve':
            new_status = 'APPROVED'
            msg = "Congratulations! Your scholarship application has been verified and approved for fund disbursement."
        elif action == 'reject':
            new_status = 'REJECTED'
            msg = f"Your application was not approved. Reason: {remarks}"
            
        cursor.execute("""
            UPDATE applications
            SET status = ?, reviewer_id = ?, reviewer_remarks = ?, reviewed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (new_status, session['user_id'], remarks, app_id))
        
        cursor.execute("""
            INSERT INTO notifications (user_id, title, message, link)
            VALUES (?, 'Scholarship Application Update', ?, '/student/my-applications')
        """, (app_data['user_id'], msg))
        
        conn.commit()
        conn.close()
        flash(f"Application status successfully updated to {new_status}.", "success")
        return redirect(url_for('admin.application_detail', app_id=app_id))
        
    cursor.execute("SELECT * FROM documents WHERE user_id = ? ORDER BY upload_date DESC", (app_data['user_id'],))
    docs = cursor.fetchall()
    
    match_info = evaluate_scholarship_match(dict(app_data), dict(app_data))
    
    conn.close()
    return render_template(
        'admin/application_detail.html',
        app_data=app_data,
        documents=docs,
        match_info=match_info
    )

@admin_bp.route('/document/<int:doc_id>/status', methods=['POST'])
@admin_required
def verify_document(doc_id):
    status = request.form.get('status')
    remarks = request.form.get('remarks', '')
    app_id = request.form.get('app_id')
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE documents SET status = ?, admin_remarks = ? WHERE id = ?
    """, (status, remarks, doc_id))
    conn.commit()
    conn.close()
    
    flash(f"Document marked as '{status}'.", "info")
    if app_id:
        return redirect(url_for('admin.application_detail', app_id=app_id))
    return redirect(url_for('admin.dashboard'))

@admin_bp.route('/disbursements', methods=['GET', 'POST'])
@admin_required
def disbursements():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        app_id = request.form.get('app_id')
        disbursed_amount = float(request.form.get('disbursed_amount', 0) or 0)
        utr_no = request.form.get('utr_no', '').strip()
        
        if not utr_no:
            utr_no = f"CIN-0000{random.randint(100000, 999999)}"
            
        cursor.execute("""
            UPDATE applications
            SET status = 'DISBURSED', disbursed_amount = ?, utr_no = ?, disbursed_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (disbursed_amount, utr_no, app_id))
        
        cursor.execute("SELECT user_id, app_code FROM applications WHERE id = ?", (app_id,))
        row = cursor.fetchone()
        if row:
            cursor.execute("""
                INSERT INTO notifications (user_id, title, message, link)
                VALUES (?, 'Scholarship Funds Disbursed!', ?, ?)
            """, (
                row['user_id'],
                f"Funds of ₹{disbursed_amount:,.2f} have been successfully transferred via DBT. Ref / UTR: {utr_no}",
                f"/student/application/{row['app_code']}/receipt"
            ))
            
        conn.commit()
        flash(f"Disbursement of ₹{disbursed_amount:,.2f} recorded with Transaction Ref: {utr_no}!", "success")
        return redirect(url_for('admin.disbursements'))
        
    cursor.execute("""
        SELECT a.*, u.name as student_name, u.email as student_email,
               s.title as scholarship_title, s.award_amount, s.award_amount_num,
               p.bank_name, p.bank_account_no, p.bank_ifsc, p.bank_holder_name
        FROM applications a
        JOIN users u ON a.user_id = u.id
        JOIN scholarships s ON a.scholarship_id = s.id
        LEFT JOIN student_profiles p ON u.id = p.user_id
        WHERE a.status IN ('APPROVED', 'DISBURSED')
        ORDER BY a.reviewed_at DESC
    """)
    records = cursor.fetchall()
    
    cursor.execute("SELECT COALESCE(SUM(disbursed_amount), 0) as total FROM applications WHERE status = 'DISBURSED'")
    total_disbursed = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as cnt FROM applications WHERE status = 'APPROVED'")
    pending_disbursement_count = cursor.fetchone()['cnt']
    
    conn.close()
    return render_template(
        'admin/disbursements.html',
        records=records,
        total_disbursed=total_disbursed,
        pending_disbursement_count=pending_disbursement_count
    )

@admin_bp.route('/scholarships', methods=['GET', 'POST'])
@admin_required
def manage_scholarships():
    conn = get_db()
    cursor = conn.cursor()
    
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        slug = title.lower().replace(' ', '-').replace('/', '-')[:60]
        provider = request.form.get('provider', '').strip()
        provider_type = request.form.get('provider_type', 'Government')
        description = request.form.get('description', '').strip()
        full_details = request.form.get('full_details', '').strip()
        award_amount = request.form.get('award_amount', '').strip()
        award_amount_num = float(request.form.get('award_amount_num', 0) or 0)
        award_period = request.form.get('award_period', 'Annual')
        min_percentage = float(request.form.get('min_percentage', 0) or 0)
        max_annual_income = float(request.form.get('max_annual_income', 10000000) or 10000000)
        eligible_categories = request.form.get('eligible_categories', 'All')
        eligible_genders = request.form.get('eligible_genders', 'All')
        eligible_education_levels = request.form.get('eligible_education_levels', 'All')
        eligible_states = request.form.get('eligible_states', 'All India')
        rural_preference = 1 if request.form.get('rural_preference') else 0
        required_docs = request.form.get('required_docs', 'Income Certificate,Marksheet,Aadhaar Card')
        deadline = request.form.get('deadline', '2026-12-31')
        featured = 1 if request.form.get('featured') else 0
        
        cursor.execute("""
            INSERT INTO scholarships (
                title, slug, provider, provider_type, description, full_details,
                award_amount, award_amount_num, award_period, min_percentage, max_annual_income,
                eligible_categories, eligible_genders, eligible_education_levels, eligible_states,
                rural_preference, required_docs, deadline, featured, active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, (
            title, slug, provider, provider_type, description, full_details,
            award_amount, award_amount_num, award_period, min_percentage, max_annual_income,
            eligible_categories, eligible_genders, eligible_education_levels, eligible_states,
            rural_preference, required_docs, deadline, featured
        ))
        conn.commit()
        flash(f"Scholarship '{title}' successfully added and published to the portal!", "success")
        return redirect(url_for('admin.manage_scholarships'))
        
    cursor.execute("SELECT * FROM scholarships ORDER BY id DESC")
    scholarships = cursor.fetchall()
    conn.close()
    return render_template('admin/manage_scholarships.html', scholarships=scholarships)
