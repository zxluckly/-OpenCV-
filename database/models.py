from datetime import datetime

class User:
    def __init__(self, user_id=None, username='', password='', role='patient', 
                 name='', age=0, gender='', created_at=None):
        self.user_id = user_id
        self.username = username
        self.password = password
        self.role = role
        self.name = name
        self.age = age
        self.gender = gender
        self.created_at = created_at or datetime.now()

class TrainingRecord:
    def __init__(self, record_id=None, user_id=None, action_type='', 
                 score=0.0, duration=0.0, error_details='', 
                 training_date=None):
        self.record_id = record_id
        self.user_id = user_id
        self.action_type = action_type
        self.score = score
        self.duration = duration
        self.error_details = error_details
        self.training_date = training_date or datetime.now()

class TrainingPlan:
    def __init__(self, plan_id=None, patient_id=None, doctor_id=None,
                 action_type='', target_count=0, target_score=0.0,
                 notes='', created_at=None):
        self.plan_id = plan_id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.action_type = action_type
        self.target_count = target_count
        self.target_score = target_score
        self.notes = notes
        self.created_at = created_at or datetime.now()
