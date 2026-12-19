import os
from datetime import datetime
from flask import Flask, send_from_directory, session
from config import Config
from database import get_db, init_db
from auth_utils import login_required

from blueprints.auth import auth_bp
from blueprints.public import public_bp
from blueprints.student import student_bp
from blueprints.admin import admin_bp
from blueprints.api import api_bp

app = Flask(__name__)
app.config.from_object(Config)

# Register Blueprints
app.register_blueprint(public_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(student_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(api_bp)

@app.context_processor
def inject_global_vars():
    user = None
    unread_notifications = 0
    student_profile = None
    if 'user_id' in session:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (session['user_id'],))
        user = cursor.fetchone()
        
        cursor.execute("SELECT COUNT(*) as cnt FROM notifications WHERE user_id = ? AND is_read = 0", (session['user_id'],))
        row = cursor.fetchone()
        unread_notifications = row['cnt'] if row else 0
        
        if session.get('role') == 'student':
            cursor.execute("SELECT * FROM student_profiles WHERE user_id = ?", (session['user_id'],))
            student_profile = cursor.fetchone()
        conn.close()
    return {
        'current_user': user,
        'unread_notifications': unread_notifications,
        'current_student_profile': student_profile,
        'now_year': datetime.now().year
    }

@app.route('/uploads/<filename>')
@login_required
def view_upload(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    init_db()
    print("AI-Powered Scholarship Portal running at http://127.0.0.1:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)
