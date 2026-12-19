from flask import Blueprint, render_template, request, session, abort
from database import get_db
from recommender import evaluate_scholarship_match

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def index():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scholarships WHERE active = 1 ORDER BY featured DESC, id ASC LIMIT 6")
    featured_scholarships = cursor.fetchall()
    
    cursor.execute("SELECT COUNT(*) as total FROM scholarships WHERE active = 1")
    total_scholarships = cursor.fetchone()['total']
    
    cursor.execute("SELECT COUNT(*) as total FROM users WHERE role = 'student'")
    total_students = cursor.fetchone()['total']
    
    cursor.execute("SELECT COALESCE(SUM(disbursed_amount), 0) as total_disbursed FROM applications WHERE status = 'DISBURSED'")
    total_disbursed = cursor.fetchone()['total_disbursed']
    
    cursor.execute("SELECT COUNT(*) as total FROM applications WHERE status IN ('APPROVED', 'DISBURSED')")
    total_awarded = cursor.fetchone()['total']
    
    conn.close()
    return render_template(
        'index.html',
        featured_scholarships=featured_scholarships,
        total_scholarships=total_scholarships,
        total_students=total_students,
        total_disbursed=total_disbursed,
        total_awarded=total_awarded
    )

@public_bp.route('/scholarships')
def scholarship_list():
    query = request.args.get('q', '').strip()
    category = request.args.get('category', '')
    edu_level = request.args.get('education_level', '')
    provider_type = request.args.get('provider_type', '')
    gender = request.args.get('gender', '')
    state = request.args.get('state', '')
    max_income = request.args.get('max_income', type=float)
    
    conn = get_db()
    cursor = conn.cursor()
    
    sql = "SELECT * FROM scholarships WHERE active = 1"
    params = []
    
    if query:
        sql += " AND (title LIKE ? OR description LIKE ? OR provider LIKE ?)"
        term = f"%{query}%"
        params.extend([term, term, term])
    if provider_type:
        sql += " AND provider_type = ?"
        params.append(provider_type)
    if gender and gender != 'All':
        sql += " AND (eligible_genders = 'All' OR eligible_genders = ?)"
        params.append(gender)
    if max_income:
        sql += " AND max_annual_income >= ?"
        params.append(max_income)
        
    sql += " ORDER BY featured DESC, id ASC"
    cursor.execute(sql, params)
    scholarships = cursor.fetchall()
    
    student_profile = None
    if session.get('role') == 'student':
        cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (session['user_id'],))
        profile_row = cursor.fetchone()
        if profile_row:
            student_profile = dict(profile_row)
            
    scored_scholarships = []
    for s in scholarships:
        s_dict = dict(s)
        if student_profile:
            s_dict['ai_match'] = evaluate_scholarship_match(student_profile, s_dict)
        else:
            s_dict['ai_match'] = None
        scored_scholarships.append(s_dict)
        
    if student_profile:
        scored_scholarships.sort(key=lambda x: (x['ai_match']['is_eligible'], x['ai_match']['score']), reverse=True)
        
    conn.close()
    return render_template(
        'scholarships.html',
        scholarships=scored_scholarships,
        query=query,
        selected_category=category,
        selected_edu=edu_level,
        selected_provider=provider_type,
        selected_gender=gender,
        selected_state=state,
        selected_income=max_income
    )

@public_bp.route('/scholarship/<slug>')
def scholarship_detail(slug):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scholarships WHERE slug = ? AND active = 1", (slug,))
    scholarship = cursor.fetchone()
    
    if not scholarship:
        conn.close()
        abort(404)
        
    already_applied = False
    application_info = None
    match_info = None
    
    if session.get('role') == 'student':
        cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (session['user_id'],))
        profile_row = cursor.fetchone()
        if profile_row:
            match_info = evaluate_scholarship_match(dict(profile_row), dict(scholarship))
            
        cursor.execute("SELECT * FROM applications WHERE user_id = ? AND scholarship_id = ?", 
                       (session['user_id'], scholarship['id']))
        app_row = cursor.fetchone()
        if app_row:
            already_applied = True
            application_info = app_row
            
    conn.close()
    return render_template(
        'scholarship_detail.html',
        scholarship=scholarship,
        already_applied=already_applied,
        application_info=application_info,
        match_info=match_info
    )

@public_bp.route('/faq')
def faq():
    return render_template('faq.html')

@public_bp.route('/about')
def about():
    return render_template('about.html')
