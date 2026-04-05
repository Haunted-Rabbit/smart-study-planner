from flask import Blueprint, request, jsonify
from ..models import Subject, StudySession, User
from ..extensions import db
from sqlalchemy import func # We need this for the "Sum" math
from datetime import datetime

study_bp = Blueprint('study', __name__)

# 1. ADD A NEW SUBJECT
@study_bp.route('/add_subject', methods=['POST'])
def add_subject():
    data = request.get_json()
    
    # We need to convert the string "2024-06-15" into a Python Date object
    deadline_date = None
    if data.get('deadline'):
        deadline_date = datetime.strptime(data['deadline'], '%Y-%m-%d').date()

    new_subject = Subject(
        name=data['name'], 
        target_hours=data['target_hours'], 
        user_id=data['user_id'],
        difficulty=data.get('difficulty', 1), # Default to 1 if not provided
        deadline=deadline_date                # Save the converted date
    )
    
    db.session.add(new_subject)
    db.session.commit()
    
    return jsonify({"message": "Subject added successfully!"}), 201

# 2. ADD A STUDY SESSION
@study_bp.route('/add_session', methods=['POST'])
def add_session():
    data = request.get_json()
    new_session = StudySession(
        hours_studied=data['hours_studied'],
        user_id=data['user_id'],
        subject_id=data['subject_id']
    )
    db.session.add(new_session)
    db.session.commit()
    return jsonify({"message": "Session recorded!"}), 201

# 3. GET DASHBOARD DATA (List of all subjects + progress)
@study_bp.route('/dashboard/<int:user_id>', methods=['GET'])
def get_dashboard(user_id):
    subjects = Subject.query.filter_by(user_id=user_id).all()
    output = []
    
    for sub in subjects:
        # Calculate total hours studied for this subject
        total_hours = db.session.query(func.sum(StudySession.hours_studied))\
            .filter(StudySession.subject_id == sub.id).scalar() or 0
        
        output.append({
            "id": sub.id,
            "name": sub.name,
            "target": sub.target_hours,
            "studied": total_hours,
            "remaining": max(0, sub.target_hours - total_hours)
        })
    return jsonify(output)

# 4. AI SUGGESTIONS LOGIC
@study_bp.route('/suggestions/<int:user_id>', methods=['GET'])
def get_suggestions(user_id):
    subjects = Subject.query.filter_by(user_id=user_id).all()
    suggestions = []
    
    today = datetime.utcnow().date()

    for sub in subjects:
        # 1. Calculate hours studied so far
        total_studied = db.session.query(func.sum(StudySession.hours_studied))\
            .filter(StudySession.subject_id == sub.id).scalar() or 0
        
        hours_remaining = max(0, sub.target_hours - total_studied)
        
        # 2. Calculate days remaining until deadline
        if sub.deadline:
            days_left = (sub.deadline - today).days
            if days_left <= 0:
                days_left = 0.5 # Avoid division by zero, treat as "due now"
        else:
            days_left = 30 # Default to a month if no deadline

        # 3. THE "AI" FORMULA: Priority Score
        # (Hours Remaining / Days Left) * Difficulty level
        # A high score means you need to study MANY hours in FEW days.
        priority_score = (hours_remaining / days_left) * sub.difficulty

        # 4. Generate Smart Messages based on Score
        if priority_score > 5:
            suggestions.append({
                "subject": sub.name,
                "priority": "CRITICAL",
                "message": f"CRITICAL: You need {hours_remaining} more hours for {sub.name} with only {int(days_left)} days left. Focus here first!"
            })
        elif priority_score > 2:
            suggestions.append({
                "subject": sub.name,
                "priority": "MEDIUM",
                "message": f"Update: {sub.name} is becoming a priority. Try to finish 1-2 hours today."
            })
        elif hours_remaining == 0:
            suggestions.append({
                "subject": sub.name,
                "priority": "COMPLETED",
                "message": f"Great job! You've met your goal for {sub.name}."
            })

    # Sort suggestions so CRITICAL ones appear first
    suggestions.sort(key=lambda x: x.get('priority') == 'CRITICAL', reverse=True)

    if not suggestions:
        return jsonify({"suggestions": [{"message": "No subjects found. Add one to get started!"}]})

    return jsonify({"suggestions": suggestions})

@study_bp.route('/delete_subject/<int:subject_id>', methods=['DELETE'])
def delete_subject(subject_id):
    # 1. Find the subject
    subject = Subject.query.get(subject_id)
    
    if not subject:
        return jsonify({"message": "Subject not found"}), 404
    
    try:
        # 2. MANUALLY DELETE SESSIONS FIRST
        # This solves the IntegrityError by removing the "children" before the "parent"
        StudySession.query.filter_by(subject_id=subject_id).delete()
        
        # 3. DELETE THE SUBJECT
        db.session.delete(subject)
        
        # 4. COMMIT BOTH CHANGES
        db.session.commit()
        
        return jsonify({"message": "Subject and all sessions deleted successfully!"}), 200
        
    except Exception as e:
        db.session.rollback() # Undo changes if something goes wrong
        return jsonify({"message": f"Error: {str(e)}"}), 500
    
#I developed a Weighted Priority Algorithm that calculates a study score by analyzing 
# the ratio of remaining workload to the time-to-deadline, 
# adjusted by a subject difficulty coefficient."