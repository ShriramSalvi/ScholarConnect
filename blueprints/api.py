from flask import Blueprint, request, jsonify
from database import get_db
from recommender import get_recommendations_for_student

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/live-match', methods=['POST'])
def api_live_match():
    data = request.get_json() or {}
    mock_student = {
        'marks_current': float(data.get('marks', 75)),
        'annual_income': float(data.get('income', 200000)),
        'category': data.get('category', 'General'),
        'gender': data.get('gender', 'Male'),
        'current_education_level': data.get('education_level', 'Undergraduate'),
        'state': data.get('state', 'Maharashtra'),
        'rural_urban': data.get('rural_urban', 'Rural')
    }
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scholarships WHERE active = 1")
    scholarships = cursor.fetchall()
    conn.close()
    
    ranked = get_recommendations_for_student(mock_student, scholarships)
    return jsonify({
        'status': 'success',
        'count': len(ranked),
        'results': ranked[:5]
    })
