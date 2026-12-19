import sqlite3

def to_dict(obj):
    if obj is None:
        return {}
    if isinstance(obj, sqlite3.Row):
        return dict(obj)
    if isinstance(obj, dict):
        return obj
    try:
        return dict(obj)
    except Exception:
        return {}

def evaluate_scholarship_match(student_profile_raw, scholarship_raw):
    """
    Evaluates student eligibility and calculates an AI match score (0-100%)
    against a given scholarship criteria.
    """
    student_profile = to_dict(student_profile_raw)
    scholarship = to_dict(scholarship_raw)

    if not student_profile:
        return {
            "score": 50,
            "is_eligible": False,
            "badge": "Profile Incomplete",
            "badge_color": "yellow",
            "reasons_met": ["Complete your profile to get personalized AI matching."],
            "reasons_missed": ["No profile data available."]
        }
    
    score = 100
    is_eligible = True
    reasons_met = []
    reasons_missed = []
    
    # 1. Academic Performance Check
    student_score = max(
        float(student_profile.get("marks_current") or 0),
        float(student_profile.get("marks_12th") or 0),
        float(student_profile.get("marks_diploma") or 0),
        float(student_profile.get("marks_10th") or 0)
    )
    min_req_marks = float(scholarship.get("min_percentage") or 0)
    
    if min_req_marks > 0:
        if student_score >= min_req_marks:
            reasons_met.append(f"Academic Score: Your {student_score:.1f}% meets the minimum requirement of {min_req_marks:.1f}%.")
            if student_score >= min_req_marks + 15:
                score += 5
        else:
            diff = min_req_marks - student_score
            is_eligible = False
            penalty = min(35, int(diff * 2.5))
            score -= penalty
            reasons_missed.append(f"Academic Score: Requires min {min_req_marks:.1f}%, your profile indicates {student_score:.1f}%.")
    else:
        reasons_met.append("No strict minimum academic percentage cutoff required.")

    # 2. Income Category Check
    max_income = float(scholarship.get("max_annual_income") or 10000000)
    student_income = float(student_profile.get("annual_income") or 0)
    
    if max_income < 10000000:
        if student_income <= max_income:
            income_lakh = max_income / 100000
            reasons_met.append(f"Family Income: ₹{student_income:,.0f} is well within the ceiling limit of ₹{income_lakh:.1f} Lakh/yr.")
            if student_income <= 250000:
                score += 5
        else:
            is_eligible = False
            score -= 30
            reasons_missed.append(f"Family Income: ₹{student_income:,.0f} exceeds max limit of ₹{max_income:,.0f}/yr.")
    else:
        reasons_met.append("Open to all income categories.")

    # 3. Social Category Check
    # NOTE: use "or" instead of dict.get's default arg — the default only
    # kicks in when the key is *missing*, not when the DB column exists but is NULL.
    eligible_cats = scholarship.get("eligible_categories") or "All"
    student_cat = student_profile.get("category") or "General"
    
    if eligible_cats and eligible_cats != "All":
        allowed_list = [c.strip().upper() for c in eligible_cats.split(",")]
        if student_cat.upper() in allowed_list or "ALL" in allowed_list:
            reasons_met.append(f"Category Match: Valid for {student_cat} applicants.")
            score += 5
        else:
            is_eligible = False
            score -= 25
            reasons_missed.append(f"Category: Designated for {eligible_cats} (Your profile: {student_cat}).")
    else:
        reasons_met.append(f"Social Category: Open to all categories ({student_cat}).")

    # 4. Gender Check
    eligible_genders = scholarship.get("eligible_genders") or "All"
    student_gender = student_profile.get("gender") or "All"
    
    if eligible_genders and eligible_genders != "All":
        if student_gender.lower() == eligible_genders.lower():
            reasons_met.append(f"Gender Requirement: Perfectly matches ({eligible_genders}).")
            score += 5
        else:
            is_eligible = False
            score -= 30
            reasons_missed.append(f"Gender: Reserved for {eligible_genders} applicants only.")
    else:
        reasons_met.append("Gender: Open to all genders.")

    # 5. Education Level / Course Check
    eligible_edu = scholarship.get("eligible_education_levels") or "All"
    student_edu = student_profile.get("current_education_level") or ""
    
    if eligible_edu and eligible_edu != "All" and student_edu:
        edu_list = [e.strip().lower() for e in eligible_edu.split(",")]
        student_edu_clean = student_edu.lower()
        
        matches_edu = any(edu in student_edu_clean or student_edu_clean in edu for edu in edu_list)
        if matches_edu:
            reasons_met.append(f"Education Level: Valid for {student_edu}.")
        else:
            is_eligible = False
            score -= 20
            reasons_missed.append(f"Education Level: Intended for {eligible_edu} (Your level: {student_edu}).")
    else:
        reasons_met.append("Education Level: Open across study streams.")

    # 6. State Domicile Check
    eligible_states = scholarship.get("eligible_states") or "All India"
    student_state = student_profile.get("state") or ""
    
    if eligible_states and eligible_states != "All India" and student_state:
        state_list = [s.strip().lower() for s in eligible_states.split(",")]
        if student_state.lower() in state_list:
            reasons_met.append(f"Domicile Match: Valid for {student_state} state residents.")
        else:
            is_eligible = False
            score -= 25
            reasons_missed.append(f"State Domicile: Restricted to {eligible_states} (Your state: {student_state}).")
    else:
        reasons_met.append("Domicile: Pan-India eligibility.")

    # 7. Rural & Underprivileged Student Priority
    if scholarship.get("rural_preference") and student_profile.get("rural_urban") == "Rural":
        score += 10
        reasons_met.append("Rural Student Preference: Special priority boost applied for rural background.")

    # Final scoring clamp
    if not is_eligible:
        final_score = max(15, min(score, 68))
        badge = f"{final_score}% Partial / Ineligible"
        badge_color = "red"
    else:
        final_score = min(99 if score < 100 else 100, max(75, score))
        if final_score >= 90:
            badge = f"{final_score}% High Match"
            badge_color = "green"
        else:
            badge = f"{final_score}% Good Match"
            badge_color = "blue"
            
    return {
        "score": final_score,
        "is_eligible": is_eligible,
        "badge": badge,
        "badge_color": badge_color,
        "reasons_met": reasons_met,
        "reasons_missed": reasons_missed
    }


def get_recommendations_for_student(student_profile, all_scholarships):
    ranked = []
    for s in all_scholarships:
        match_info = evaluate_scholarship_match(student_profile, s)
        s_dict = to_dict(s)
        s_dict["ai_match"] = match_info
        ranked.append(s_dict)
        
    ranked.sort(key=lambda x: (x["ai_match"]["is_eligible"], x["ai_match"]["score"]), reverse=True)
    return ranked