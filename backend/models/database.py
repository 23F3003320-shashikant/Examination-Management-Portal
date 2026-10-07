from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False) #Admin, Examiner, Student
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)

class Examiner(db.Model):
    __tablename__ = 'examiners'
    examiner_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(15), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='active')  # active, inactive

class Student(db.Model):
    __tablename__ = 'students'
    student_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    course_id = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(15), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='active')  # active, inactive

class Course(db.Model):
    __tablename__ = 'courses'
    course_id = db.Column(db.String(100), primary_key=True)
    course_name = db.Column(db.String(100), nullable=False)
    course_code = db.Column(db.String(10), unique=True, nullable=False)
    Description = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='active')  # active, inactive

class Exam(db.Model):
    __tablename__ = 'examinations'
    exam_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.String(100), nullable=False)
    exam_name = db.Column(db.String(100), nullable=False)
    exam_type = db.Column(db.String(50), nullable=False)  # Viva / Practical / Project Demo / Assessment
    status = db.Column(db.String(20), nullable=False, default='scheduled')  # scheduled, completed, canceled
    Duration = db.Column(db.Integer, nullable=False) 
    max_marks = db.Column(db.Integer, nullable=False)
    Weighted_marks = db.Column(db.Float, nullable=False)  
    slot_created_start = db.Column(db.DateTime, nullable=False) 
    slot_created_end = db.Column(db.DateTime, nullable=False) 
    slot_Booking_start = db.Column(db.DateTime, nullable=False)
    slot_Booking_end = db.Column(db.DateTime, nullable=False) 
    Exam_Status = db.Column(db.String(20), nullable=False)  # Draft / Slot Creation / Booking Open / Closed / Completed


class Exam_Rubric(db.Model):
    __tablename__ = 'exam_rubrics'
    rubric_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, nullable=False)
    criterion_name = db.Column(db.String(255), nullable=False)
    Maximum_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255), nullable=True)

class Exam_Slot(db.Model):
    __tablename__ = 'exam_slots'
    slot_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, nullable=False)
    examiner_id = db.Column(db.Integer, nullable=False)
    Date = db.Column(db.Date, nullable=False)
    slot_start_time = db.Column(db.DateTime, nullable=False)
    slot_end_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='available')  # available, booked, completed
    maximum_students = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='available')  #Available/ Full /Cancelled /Completed
    Meeting_link = db.Column(db.String(255), nullable=True)

class Booking(db.Model):
    __tablename__ = 'bookings'
    booking_id = db.Column(db.Integer, primary_key=True)
    slot_id = db.Column(db.Integer, nullable=False)
    student_id = db.Column(db.Integer, nullable=False)
    booking_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='booked')  # booked, canceled, completed 

class Evaluation(db.Model):
    __tablename__ = 'evaluations'
    evaluation_id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, nullable=False)
    student_id = db.Column(db.Integer, nullable=False)
    examiner_id = db.Column(db.Integer, nullable=False)
    total_marks = db.Column(db.Float, nullable=False)
    remarks = db.Column(db.String(255), nullable=True)
    evaluation_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')  # pending, completed






