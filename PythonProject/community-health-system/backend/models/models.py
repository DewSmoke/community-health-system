from extensions import db
from datetime import datetime

class Resident(db.Model):
    __tablename__ = 'residents'
    
    resident_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    id_card = db.Column(db.String(18), unique=True, nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    address = db.Column(db.String(200))
    emergency_contact = db.Column(db.String(50))
    emergency_phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    health_checks = db.relationship('HealthCheckRecord', backref='resident', lazy=True)
    medical_histories = db.relationship('MedicalHistory', backref='resident', lazy=True)
    appointments = db.relationship('DoctorAppointment', backref='resident', lazy=True)
    consultations = db.relationship('Consultation', backref='resident', lazy=True)
    
    def to_dict(self):
        return {
            'resident_id': self.resident_id,
            'name': self.name,
            'gender': self.gender,
            'age': self.age,
            'id_card': self.id_card,
            'phone': self.phone,
            'address': self.address,
            'emergency_contact': self.emergency_contact,
            'emergency_phone': self.emergency_phone,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else None
        }

class HealthCheckRecord(db.Model):
    __tablename__ = 'health_check_records'
    
    check_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('residents.resident_id'), nullable=False)
    operator_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    blood_pressure_systolic = db.Column(db.Float)
    blood_pressure_diastolic = db.Column(db.Float)
    blood_sugar = db.Column(db.Float)
    temperature = db.Column(db.Float)
    heart_rate = db.Column(db.Integer)
    check_date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    def to_dict(self):
        return {
            'check_id': self.check_id,
            'resident_id': self.resident_id,
            'resident_name': self.resident.name if self.resident else None,
            'operator_id': self.operator_id,
            'blood_pressure_systolic': self.blood_pressure_systolic,
            'blood_pressure_diastolic': self.blood_pressure_diastolic,
            'blood_sugar': self.blood_sugar,
            'temperature': self.temperature,
            'heart_rate': self.heart_rate,
            'check_date': self.check_date.strftime('%Y-%m-%d %H:%M:%S') if self.check_date else None,
            'notes': self.notes
        }

class MedicalHistory(db.Model):
    __tablename__ = 'medical_histories'
    
    history_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('residents.resident_id'), nullable=False)
    disease_name = db.Column(db.String(100), nullable=False)
    diagnosis_date = db.Column(db.Date)
    treatment = db.Column(db.Text)
    status = db.Column(db.String(20), default='active')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'history_id': self.history_id,
            'resident_id': self.resident_id,
            'resident_name': self.resident.name if self.resident else None,
            'disease_name': self.disease_name,
            'diagnosis_date': self.diagnosis_date.strftime('%Y-%m-%d') if self.diagnosis_date else None,
            'treatment': self.treatment,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

class DoctorAppointment(db.Model):
    __tablename__ = 'doctor_appointments'

    appointment_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('residents.resident_id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    appointment_date = db.Column(db.DateTime, nullable=False)
    time_slot = db.Column(db.String(20))
    reason = db.Column(db.String(200))
    status = db.Column(db.String(20), default='pending')
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'appointment_id': self.appointment_id,
            'resident_id': self.resident_id,
            'resident_name': self.resident.name if self.resident else None,
            'doctor_id': self.doctor_id,
            'doctor_name': self.doctor.name if self.doctor else None,
            'appointment_date': self.appointment_date.strftime('%Y-%m-%d %H:%M:%S') if self.appointment_date else None,
            'time_slot': self.time_slot,
            'reason': self.reason,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

class Consultation(db.Model):
    __tablename__ = 'consultations'
    
    consultation_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('residents.resident_id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    answered_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'consultation_id': self.consultation_id,
            'resident_id': self.resident_id,
            'resident_name': self.resident.name if self.resident else None,
            'doctor_id': self.doctor_id,
            'doctor_name': self.doctor.name if self.doctor else None,
            'question': self.question,
            'answer': self.answer,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
            'answered_at': self.answered_at.strftime('%Y-%m-%d %H:%M:%S') if self.answered_at else None
        }

class Medicine(db.Model):
    __tablename__ = 'medicines'
    
    medicine_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))
    specification = db.Column(db.String(100))
    manufacturer = db.Column(db.String(100))
    indications = db.Column(db.Text)
    dosage = db.Column(db.Text)
    contraindications = db.Column(db.Text)
    side_effects = db.Column(db.Text)
    storage = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'medicine_id': self.medicine_id,
            'name': self.name,
            'category': self.category,
            'specification': self.specification,
            'manufacturer': self.manufacturer,
            'indications': self.indications,
            'dosage': self.dosage,
            'contraindications': self.contraindications,
            'side_effects': self.side_effects,
            'storage': self.storage,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

class User(db.Model):
    __tablename__ = 'users'
    
    user_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    department = db.Column(db.String(100))
    title = db.Column(db.String(50))
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    health_checks = db.relationship('HealthCheckRecord', backref='operator', lazy=True)
    appointments = db.relationship('DoctorAppointment', backref='doctor', lazy=True)
    consultations = db.relationship('Consultation', backref='doctor', lazy=True)
    health_knowledge = db.relationship('HealthKnowledge', backref='author', lazy=True)
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'username': self.username,
            'name': self.name,
            'role': self.role,
            'phone': self.phone,
            'email': self.email,
            'department': self.department,
            'title': self.title,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

class HealthKnowledge(db.Model):
    __tablename__ = 'health_knowledge'

    knowledge_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50))
    content = db.Column(db.Text, nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    publish_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='published')
    views = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            'knowledge_id': self.knowledge_id,
            'title': self.title,
            'category': self.category,
            'content': self.content,
            'author_id': self.author_id,
            'author_name': self.author.name if self.author else None,
            'publish_date': self.publish_date.strftime('%Y-%m-%d %H:%M:%S') if self.publish_date else None,
            'status': self.status,
            'views': self.views
        }

class ChatMessage(db.Model):
    __tablename__ = 'chat_messages'

    message_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    consultation_id = db.Column(db.Integer, db.ForeignKey('consultations.consultation_id'), nullable=False)
    sender_id = db.Column(db.Integer, nullable=False)
    sender_type = db.Column(db.String(20), nullable=False)
    message_content = db.Column(db.Text, nullable=False)
    message_type = db.Column(db.String(20), default='text')
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    consultation = db.relationship('Consultation', backref='messages')

    def to_dict(self):
        return {
            'message_id': self.message_id,
            'consultation_id': self.consultation_id,
            'sender_id': self.sender_id,
            'sender_type': self.sender_type,
            'message_content': self.message_content,
            'message_type': self.message_type,
            'is_read': self.is_read,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

class DoctorSchedule(db.Model):
    __tablename__ = 'doctor_schedules'

    schedule_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    schedule_date = db.Column(db.Date, nullable=False)
    shift = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), default='scheduled')
    max_consultations = db.Column(db.Integer, default=10)
    current_consultations = db.Column(db.Integer, default=0)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    doctor = db.relationship('User', backref='schedules')

    def to_dict(self):
        return {
            'schedule_id': self.schedule_id,
            'doctor_id': self.doctor_id,
            'doctor_name': self.doctor.name if self.doctor else None,
            'doctor_department': self.doctor.department if self.doctor else None,
            'doctor_title': self.doctor.title if self.doctor else None,
            'schedule_date': self.schedule_date.strftime('%Y-%m-%d') if self.schedule_date else None,
            'shift': self.shift,
            'status': self.status,
            'max_consultations': self.max_consultations,
            'current_consultations': self.current_consultations,
            'available': self.max_consultations - self.current_consultations,
            'notes': self.notes
        }

class DoctorWorkSchedule(db.Model):
    __tablename__ = 'doctor_work_schedules'

    schedule_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    doctor_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)
    time_slot = db.Column(db.String(20), nullable=False)
    max_appointments = db.Column(db.Integer, default=5)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    doctor = db.relationship('User', backref='work_schedules')

    def to_dict(self):
        return {
            'schedule_id': self.schedule_id,
            'doctor_id': self.doctor_id,
            'doctor_name': self.doctor.name if self.doctor else None,
            'doctor_department': self.doctor.department if self.doctor else None,
            'day_of_week': self.day_of_week,
            'time_slot': self.time_slot,
            'max_appointments': self.max_appointments,
            'is_active': self.is_active
        }

class AppointmentReminder(db.Model):
    __tablename__ = 'appointment_reminders'

    reminder_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey('doctor_appointments.appointment_id'), nullable=False)
    reminder_type = db.Column(db.String(20), default='one_day_before')
    is_sent = db.Column(db.Boolean, default=False)
    sent_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    appointment = db.relationship('DoctorAppointment', backref='reminders')

    def to_dict(self):
        return {
            'reminder_id': self.reminder_id,
            'appointment_id': self.appointment_id,
            'reminder_type': self.reminder_type,
            'is_sent': self.is_sent,
            'sent_at': self.sent_at.strftime('%Y-%m-%d %H:%M:%S') if self.sent_at else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }

