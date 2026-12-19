import sqlite3
import os
from config import Config

def get_db():
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table with advanced security & authentication fields
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'student',
        phone TEXT,
        is_email_verified INTEGER DEFAULT 1,
        otp_code TEXT,
        otp_expires_at TIMESTAMP,
        google_id TEXT,
        last_login_at TIMESTAMP,
        session_expires_at TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Student profiles table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER UNIQUE NOT NULL,
        prn_no TEXT,
        college_name TEXT,
        dob TEXT,
        gender TEXT,
        state TEXT,
        district TEXT,
        rural_urban TEXT DEFAULT 'Rural',
        category TEXT DEFAULT 'General',
        annual_income REAL DEFAULT 0.0,
        current_education_level TEXT,
        course_branch TEXT,
        current_year_sem TEXT,
        marks_10th REAL DEFAULT 0.0,
        marks_12th REAL DEFAULT 0.0,
        marks_diploma REAL DEFAULT 0.0,
        marks_current REAL DEFAULT 0.0,
        is_first_gen_learner INTEGER DEFAULT 0,
        has_disability INTEGER DEFAULT 0,
        bank_account_no TEXT,
        bank_ifsc TEXT,
        bank_name TEXT,
        bank_holder_name TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # Documents table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        doc_type TEXT NOT NULL,
        file_name TEXT NOT NULL,
        file_path TEXT NOT NULL,
        original_name TEXT NOT NULL,
        upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status TEXT DEFAULT 'Uploaded',
        admin_remarks TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    # Scholarships table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scholarships (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        slug TEXT UNIQUE NOT NULL,
        provider TEXT NOT NULL,
        provider_type TEXT NOT NULL,
        description TEXT NOT NULL,
        full_details TEXT,
        award_amount TEXT NOT NULL,
        award_amount_num REAL DEFAULT 0.0,
        award_period TEXT DEFAULT 'Annual',
        min_percentage REAL DEFAULT 0.0,
        max_annual_income REAL DEFAULT 10000000.0,
        eligible_categories TEXT DEFAULT 'All',
        eligible_genders TEXT DEFAULT 'All',
        eligible_education_levels TEXT DEFAULT 'All',
        eligible_states TEXT DEFAULT 'All India',
        rural_preference INTEGER DEFAULT 0,
        required_docs TEXT,
        deadline TEXT NOT NULL,
        featured INTEGER DEFAULT 0,
        active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Applications table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS applications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        app_code TEXT UNIQUE NOT NULL,
        user_id INTEGER NOT NULL,
        scholarship_id INTEGER NOT NULL,
        status TEXT DEFAULT 'SUBMITTED',
        applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        reviewed_at TIMESTAMP,
        reviewer_id INTEGER,
        reviewer_remarks TEXT,
        disbursed_amount REAL,
        disbursed_at TIMESTAMP,
        utr_no TEXT,
        payment_mode TEXT DEFAULT 'Direct Benefit Transfer (DBT)',
        dbt_account_no TEXT,
        dbt_ifsc TEXT,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY (scholarship_id) REFERENCES scholarships(id) ON DELETE CASCADE
    )
    """)
    
    # Notifications table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        link TEXT,
        scholarship_id INTEGER,
        is_read INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """)
    
    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized with upgraded security schema!")
