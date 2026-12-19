import os
from werkzeug.security import generate_password_hash
from database import get_db, init_db
from config import Config

def hash_pw(password):
    return generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)

def seed():
    init_db()
    conn = get_db()
    cursor = conn.cursor()
    
    # 1. Seed Admin User (Secure Salted Hash)
    admin_pw = hash_pw("admin123")
    cursor.execute("""
        INSERT OR REPLACE INTO users (id, name, email, password_hash, role, phone, is_email_verified, last_login_at)
        VALUES (1, 'Central Scholarship Administrator', 'admin@scholarship.gov.in', ?, 'admin', '+91 9876543210', 1, CURRENT_TIMESTAMP)
    """, (admin_pw,))
    
    # 2. Seed Student Users (Secure Salted Hash)
    student1_pw = hash_pw("student123")
    cursor.execute("""
        INSERT OR REPLACE INTO users (id, name, email, password_hash, role, phone, is_email_verified, last_login_at)
        VALUES (2, 'Anand Ankade', 'anand@student.in', ?, 'student', '+91 7821841933', 1, CURRENT_TIMESTAMP)
    """, (student1_pw,))
    
    cursor.execute("""
        INSERT OR REPLACE INTO users (id, name, email, password_hash, role, phone, is_email_verified, last_login_at)
        VALUES (3, 'Purva Deshmukh', 'purva@student.in', ?, 'student', '+91 9123456780', 1, CURRENT_TIMESTAMP)
    """, (student1_pw,))
    
    # 3. Seed Student Profiles
    cursor.execute("""
        INSERT OR REPLACE INTO student_profiles (
            user_id, prn_no, college_name, dob, gender, state, district, rural_urban,
            category, annual_income, current_education_level, course_branch, current_year_sem,
            marks_10th, marks_12th, marks_diploma, marks_current, is_first_gen_learner, has_disability,
            bank_account_no, bank_ifsc, bank_name, bank_holder_name
        ) VALUES (
            2, 'RBT23ET003', 'JSPM Rajarshi Shahu College of Engineering, Pune', '2004-06-15', 'Male',
            'Maharashtra', 'Pune Rural', 'Rural', 'OBC', 180000.0,
            'Undergraduate', 'B.Tech in Electronics & Telecommunication', '3rd Year (Sem 5)',
            88.5, 84.0, 0.0, 82.5, 1, 0,
            '309810293847', 'SBIN0001234', 'State Bank of India', 'Anand Ankade'
        )
    """)
    
    cursor.execute("""
        INSERT OR REPLACE INTO student_profiles (
            user_id, prn_no, college_name, dob, gender, state, district, rural_urban,
            category, annual_income, current_education_level, course_branch, current_year_sem,
            marks_10th, marks_12th, marks_diploma, marks_current, is_first_gen_learner, has_disability,
            bank_account_no, bank_ifsc, bank_name, bank_holder_name
        ) VALUES (
            3, 'RBT23ET052', 'JSPM Rajarshi Shahu College of Engineering, Pune', '2004-09-20', 'Female',
            'Maharashtra', 'Pune', 'Semi-Urban', 'EWS', 220000.0,
            'Undergraduate', 'B.Tech in Electronics & Telecommunication', '3rd Year (Sem 5)',
            91.0, 89.5, 0.0, 87.0, 0, 0,
            '450129384712', 'HDFC0000456', 'HDFC Bank', 'Purva Deshmukh'
        )
    """)
    
    # 4. Seed Dummy Document Files & Records for Anand
    sample_docs = [
        ("income_certificate", "income_cert_anand.pdf", "Tahsildar Income Certificate (Valid 2025-26)", "Verified", "Approved by Taluka Revenue Officer"),
        ("caste_certificate", "caste_cert_anand.pdf", "OBC Caste & Non-Creamy Layer Certificate", "Verified", "Valid certificate verified with state portal"),
        ("marksheet_12", "hsc_marksheet_anand.pdf", "HSC Class 12 Marksheet (84.0%)", "Verified", "Academic marks validated"),
        ("aadhaar_card", "aadhaar_anand.pdf", "Government Aadhaar Card Identification", "Verified", "Identity verified"),
        ("bank_passbook", "bank_passbook_anand.pdf", "SBI Passbook DBT Account Copy", "Verified", "Bank details verified for DBT transfer")
    ]
    
    os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
    for doc_type, file_name, orig_name, status, remarks in sample_docs:
        file_path = os.path.join(Config.UPLOAD_FOLDER, file_name)
        if not os.path.exists(file_path):
            with open(file_path, "w") as f:
                f.write(f"Sample verification document: {orig_name}\nBelonging to student Anand Ankade (PRN: RBT23ET003)")
                
        cursor.execute("SELECT id FROM documents WHERE user_id = 2 AND doc_type = ?", (doc_type,))
        existing_doc = cursor.fetchone()
        if not existing_doc:
            cursor.execute("""
                INSERT INTO documents (user_id, doc_type, file_name, file_path, original_name, status, admin_remarks)
                VALUES (2, ?, ?, ?, ?, ?, ?)
            """, (doc_type, file_name, file_path, orig_name, status, remarks))

    # 5. Seed Scholarships with fixed IDs
    scholarships_data = [
        (
            1,
            "Tata Capital Pankh Scholarship Program 2025-26",
            "tata-capital-pankh-scholarship",
            "Tata Capital Limited CSR",
            "Corporate / CSR",
            "Financial aid for meritorious students from economically weaker sections pursuing undergraduate, diploma, or professional degrees.",
            "The Tata Capital Pankh Scholarship is an initiative of Tata Capital to support the higher education of deserving students belonging to economically disadvantaged backgrounds. The scholarship covers tuition fees and academic expenses.",
            "₹50,000 per year",
            50000.0,
            "Annual",
            60.0,
            250000.0,
            "All",
            "All",
            "Undergraduate,Diploma,Class 11-12",
            "All India",
            1,
            "Income Certificate,Previous Marksheet,College Bonafide,Aadhaar Card,Bank Passbook",
            "2026-10-31",
            1
        ),
        (
            2,
            "Reliance Foundation Undergraduate Scholarships",
            "reliance-foundation-ug-scholarship",
            "Reliance Foundation",
            "Corporate / CSR",
            "Prestigious merit-cum-means scholarship supporting full-time undergraduate students across India with mentorship and financial grants.",
            "Reliance Foundation Undergraduate Scholarships aim to support meritorious students from all over India pursuing any undergraduate degree program. Scholars are selected based on academic performance and aptitude test.",
            "Up to ₹2,00,000 for entire degree",
            200000.0,
            "Full Degree Duration",
            60.0,
            1500000.0,
            "All",
            "All",
            "Undergraduate",
            "All India",
            1,
            "Class 12 Marksheet,Family Income Proof,Bonafide Certificate,ID Proof,Photograph",
            "2026-11-15",
            1
        ),
        (
            3,
            "AICTE Pragati Scholarship for Girl Students",
            "aicte-pragati-scholarship-girls",
            "All India Council for Technical Education (AICTE)",
            "Government",
            "Empowering girl students admitted to AICTE approved technical degree/diploma institutions to pursue higher technical education.",
            "Pragati is an MHRD scheme being implemented by AICTE aimed at providing assistance for Advancement of Girls pursuing Technical Education. Up to 10,000 scholarships are awarded per year across India.",
            "₹50,000 per annum",
            50000.0,
            "Annual (up to 4 years)",
            0.0,
            800000.0,
            "All",
            "Female",
            "Undergraduate,Diploma",
            "All India",
            0,
            "AICTE Allotment Letter,Income Certificate,Class 10 & 12 Marksheets,Bank Account Details,Aadhaar Card",
            "2026-12-31",
            1
        ),
        (
            4,
            "HDFC Bank Parivartan's Badhte Kadam Scholarship",
            "hdfc-bank-badhte-kadam",
            "HDFC Bank Parivartan CSR",
            "Corporate / CSR",
            "Targeted support for high-need rural, crisis-affected, and underprivileged youth continuing school, college or ITI studies.",
            "The HDFC Bank Parivartan scholarship program supports meritorious students from economically challenged backgrounds who are undergoing personal/family crises to prevent dropout from education.",
            "₹30,000 - ₹75,000",
            75000.0,
            "Annual",
            55.0,
            600000.0,
            "All",
            "All",
            "Class 11-12,Diploma,Undergraduate,Postgraduate",
            "All India",
            1,
            "Income Proof,Current Admission Proof,Marksheets,Identity Proof,Crisis Document (if applicable)",
            "2026-09-30",
            1
        ),
        (
            5,
            "Government Post-Matric Scholarship Scheme for SC/ST/OBC",
            "govt-post-matric-sc-st-obc",
            "Ministry of Social Justice & Empowerment (NSP / MahaDBT)",
            "Government",
            "Comprehensive state and central financial support covering 100% course fees and monthly living allowance for reserved categories.",
            "Post-Matric Scholarship scheme provides financial assistance to Scheduled Caste, Scheduled Tribe, and Other Backward Class students studying at post-matriculation or post-secondary stage to enable them to complete their education.",
            "100% Tuition Fee + ₹13,500 Allowance",
            65000.0,
            "Annual",
            50.0,
            250000.0,
            "SC,ST,OBC",
            "All",
            "Class 11-12,Diploma,Undergraduate,Postgraduate",
            "Maharashtra,All India",
            1,
            "Caste Certificate,Caste Validity,Income Certificate,Domicile Certificate,Fee Receipt,Bank Passbook",
            "2026-12-15",
            1
        ),
        (
            6,
            "JSPM Rural Youth Empowerment Tech Grant 2026",
            "jspm-rural-youth-empowerment-grant",
            "JSPM Tathawade Educational Trust",
            "Institutional",
            "Special grant founded for students from rural districts of Maharashtra pursuing Engineering & Technology degrees.",
            "Instituted to support bright rural minds studying in autonomous engineering colleges, covering semester exam fees, laboratory access, and project development stipends.",
            "₹40,000 per year",
            40000.0,
            "Annual",
            65.0,
            300000.0,
            "All",
            "All",
            "Undergraduate,Diploma",
            "Maharashtra",
            1,
            "Rural Certificate / Domicile,College ID,Marksheets,Income Certificate,Electricity Bill Proof",
            "2026-10-15",
            1
        ),
        (
            7,
            "Kotak Kanya Scholarship for Professional Degree Students",
            "kotak-kanya-scholarship-2026",
            "Kotak Education Foundation",
            "Corporate / CSR",
            "Prestigious financial grant for meritorious female students from lower-income families pursuing professional courses (Engineering, MBBS, Law).",
            "Kotak Kanya Scholarship offers financial assistance to underprivileged meritorious girl students who have secured admission to 1st year professional degree courses in recognized institutes.",
            "₹1,50,000 per year",
            150000.0,
            "Annual (up to 4 years)",
            75.0,
            600000.0,
            "All",
            "Female",
            "Undergraduate",
            "All India",
            1,
            "Class 12 Marksheet,Entrance Exam Scorecard,College Admission Letter,Income Certificate,Aadhaar Card",
            "2026-10-31",
            1
        ),
        (
            8,
            "Vidyasaarathi ACC Vidyasaarathi Scholarship for B.E/B.Tech",
            "vidyasaarathi-acc-scholarship",
            "ACC Limited (NSDL e-Gov)",
            "Corporate / CSR",
            "Encouraging young undergraduate engineering students from economically disadvantaged families near ACC operation areas.",
            "Designed to assist underprivileged technical students in pursuing degree programs in Civil, Mechanical, Electronics, Electrical, and Computer Engineering.",
            "₹30,000 per year",
            30000.0,
            "Annual",
            50.0,
            500000.0,
            "All",
            "All",
            "Undergraduate,Diploma",
            "All India",
            1,
            "Income Proof,Marksheet 10th & 12th,College Fee Receipt,Bank Passbook,Identity Proof",
            "2026-11-30",
            0
        ),
        (
            9,
            "Dr. APJ Abdul Kalam Need-Based STEM Scholarship",
            "dr-kalam-need-based-stem",
            "National Innovation Educational Foundation",
            "NGO / Trust",
            "Supporting first-generation college learners and underprivileged innovators in Science, Technology, and Engineering streams.",
            "Dedicated to inspiring innovators from humble rural and semi-urban origins. Evaluates academic enthusiasm, socio-economic need, and innovative mindset.",
            "₹45,000 per year",
            45000.0,
            "Annual",
            70.0,
            350000.0,
            "All",
            "All",
            "Undergraduate,Postgraduate",
            "All India",
            1,
            "College Bonafide,Marksheets,First Gen Learner Declaration,Income Certificate,Bank Account",
            "2026-11-20",
            0
        )
    ]
    
    for s in scholarships_data:
        cursor.execute("""
            INSERT OR REPLACE INTO scholarships (
                id, title, slug, provider, provider_type, description, full_details,
                award_amount, award_amount_num, award_period, min_percentage, max_annual_income,
                eligible_categories, eligible_genders, eligible_education_levels, eligible_states,
                rural_preference, required_docs, deadline, featured, active
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """, s)

    # 6. Seed Sample Applications for Anand Ankade
    cursor.execute("""
        INSERT OR REPLACE INTO applications (
            id, app_code, user_id, scholarship_id, status, applied_at, reviewed_at, reviewer_id,
            reviewer_remarks, disbursed_amount, disbursed_at, utr_no, payment_mode,
            dbt_account_no, dbt_ifsc
        ) VALUES (
            1, 'APP-2026-8801', 2, 1, 'DISBURSED', '2026-07-10 10:30:00', '2026-07-20 14:00:00', 1,
            'All academic and revenue certificates validated. Highly eligible under rural underprivileged quota.',
            50000.0, '2026-08-01 16:45:00', 'CIN-0000316002-UTR98271', 'Direct Benefit Transfer (DBT)',
            '309810293847', 'SBIN0001234'
        )
    """)
    
    cursor.execute("""
        INSERT OR REPLACE INTO applications (
            id, app_code, user_id, scholarship_id, status, applied_at, reviewed_at, reviewer_id,
            reviewer_remarks, disbursed_amount, disbursed_at, utr_no, payment_mode,
            dbt_account_no, dbt_ifsc
        ) VALUES (
            2, 'APP-2026-9214', 2, 6, 'UNDER_VERIFICATION', '2026-08-14 11:20:00', NULL, NULL,
            'Application queued for departmental document verification.', NULL, NULL, NULL,
            'Direct Benefit Transfer (DBT)', '309810293847', 'SBIN0001234'
        )
    """)

    # 7. Seed Sample Notifications
    cursor.execute("""
        INSERT OR IGNORE INTO notifications (id, user_id, title, message, link, scholarship_id, is_read)
        VALUES (1, 2, 'Scholarship Disbursed!', 'Congratulations! ₹50,000 has been disbursed to your SBI Account for Tata Capital Pankh Scholarship (Ref: CIN-0000316002).', '/student/application/APP-2026-8801/receipt', 1, 0)
    """)
    
    cursor.execute("""
        INSERT OR IGNORE INTO notifications (id, user_id, title, message, link, scholarship_id, is_read)
        VALUES (2, 2, '🎉 New Eligible Scholarship (92% Match!)', 'Based on your OBC & rural background, you qualify for JSPM Rural Youth Empowerment Tech Grant (₹40,000/year).', '/scholarship/jspm-rural-youth-empowerment-grant', 6, 0)
    """)

    conn.commit()
    conn.close()
    print("Database seeded with salted cryptographic password hashes!")

if __name__ == '__main__':
    seed()
