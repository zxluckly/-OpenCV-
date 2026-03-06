import sqlite3
from datetime import datetime, timedelta
from config import DATABASE_PATH
from database.models import User, TrainingRecord, TrainingPlan

class DatabaseManager:
    def __init__(self):
        self.db_path = DATABASE_PATH
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                name TEXT,
                age INTEGER,
                gender TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_records (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action_type TEXT NOT NULL,
                score REAL NOT NULL,
                duration REAL NOT NULL,
                error_details TEXT,
                training_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS training_plans (
                plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                action_type TEXT NOT NULL,
                target_count INTEGER,
                target_score REAL,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (patient_id) REFERENCES users(user_id),
                FOREIGN KEY (doctor_id) REFERENCES users(user_id)
            )
        ''')
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE role='doctor'")
        if cursor.fetchone()[0] == 0:
            cursor.execute('''
                INSERT INTO users (username, password, role, name, age, gender)
                VALUES ('doctor', '123456', 'doctor', '系统医生', 35, '男')
            ''')
        
        conn.commit()
        conn.close()
    
    def create_user(self, user):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO users (username, password, role, name, age, gender)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user.username, user.password, user.role, user.name, user.age, user.gender))
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        return user_id
    
    def authenticate_user(self, username, password):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT user_id, username, password, role, name, age, gender, created_at
            FROM users WHERE username=? AND password=?
        ''', (username, password))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return User(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7])
        return None
    
    def get_user_by_id(self, user_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE user_id=?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return User(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7])
        return None
    
    def save_training_record(self, record):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO training_records (user_id, action_type, score, duration, error_details)
            VALUES (?, ?, ?, ?, ?)
        ''', (record.user_id, record.action_type, record.score, record.duration, record.error_details))
        conn.commit()
        record_id = cursor.lastrowid
        conn.close()
        return record_id
    
    def get_user_records(self, user_id, days=None):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if days:
            start_date = datetime.now() - timedelta(days=days)
            cursor.execute('''
                SELECT * FROM training_records 
                WHERE user_id=? AND training_date >= ?
                ORDER BY training_date DESC
            ''', (user_id, start_date))
        else:
            cursor.execute('''
                SELECT * FROM training_records 
                WHERE user_id=?
                ORDER BY training_date DESC
            ''', (user_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        records = []
        for row in rows:
            records.append(TrainingRecord(row[0], row[1], row[2], row[3], row[4], row[5], row[6]))
        return records
    
    def get_all_patients(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE role='patient'")
        rows = cursor.fetchall()
        conn.close()
        
        patients = []
        for row in rows:
            patients.append(User(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
        return patients
    
    def save_training_plan(self, plan):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO training_plans (patient_id, doctor_id, action_type, target_count, target_score, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (plan.patient_id, plan.doctor_id, plan.action_type, plan.target_count, plan.target_score, plan.notes))
        conn.commit()
        plan_id = cursor.lastrowid
        conn.close()
        return plan_id
    
    def get_patient_plans(self, patient_id):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM training_plans 
            WHERE patient_id=?
            ORDER BY created_at DESC
        ''', (patient_id,))
        rows = cursor.fetchall()
        conn.close()
        
        plans = []
        for row in rows:
            plans.append(TrainingPlan(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7]))
        return plans
