from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
from sqlalchemy.orm import validates

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email_id = db.Column(db.String(120), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')
    password=db.Column(db.String(225), nullable=False)

    @validates('password')
    def hash_password(self, key, password):
        return generate_password_hash(password)

    examiner = db.relationship('Examiner', back_populates='user', uselist=False)
    student = db.relationship('Student', back_populates='user', uselist=False)


class Examiner(db.Model):
    __tablename__ = 'examiners'

    examiner_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    contact_number = db.Column(db.String(10), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='active')

    user = db.relationship('User', back_populates='examiner')
    slots = db.relationship('ExamSlot', back_populates='examiner')
    evaluations = db.relationship('Evaluation', back_populates='examiner')
    assigned_exams = db.relationship('ExamExaminer', back_populates='examiner')

    
class ExamExaminer(db.Model):
    __tablename__ = 'exam_examiners'

    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam_details.exam_id'), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey('examiners.examiner_id'), nullable=False)

    __table_args__ = (db.UniqueConstraint('exam_id', 'examiner_id', name='uq_exam_examiner'),)

    exam = db.relationship('ExamDetails', back_populates='assigned_examiners')
    examiner = db.relationship('Examiner', back_populates='assigned_exams')

class Course(db.Model):
    __tablename__ = 'courses'

    course_id = db.Column(db.String(100), primary_key=True)
    course_name = db.Column(db.String(100), nullable=False)
    course_code = db.Column(db.String(10), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='active')
    course_department = db.Column(db.String(100), nullable=False)

    students = db.relationship('Student', back_populates='course')
    exams = db.relationship('ExamDetails', back_populates='course')


class Student(db.Model):
    __tablename__ = 'students'

    student_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    course_id = db.Column(db.String(100), db.ForeignKey('courses.course_id'), nullable=False)
    contact_number = db.Column(db.String(10), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='active')

    user = db.relationship('User', back_populates='student')
    course = db.relationship('Course', back_populates='students')
    bookings = db.relationship('Booking', back_populates='student')
    evaluations = db.relationship('Evaluation', back_populates='student')


class ExamCenter(db.Model):
    __tablename__ = 'exam_center'

    center_id = db.Column(db.Integer, primary_key=True)
    center_name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(255), nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='active')

    slots = db.relationship('ExamSlot', back_populates='center')


class ExamDetails(db.Model):
    __tablename__ = 'exam_details'

    exam_id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.String(100), db.ForeignKey('courses.course_id'), nullable=False)
    exam_name = db.Column(db.String(100), nullable=False)
    exam_type = db.Column(db.String(50), nullable=False)
    exam_mode = db.Column(db.String(50), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Draft')
    duration = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    weighted_marks = db.Column(db.Float, nullable=False)
    slot_created_start = db.Column(db.DateTime, nullable=False)
    slot_created_end = db.Column(db.DateTime, nullable=False)
    slot_booking_start = db.Column(db.DateTime, nullable=False)
    slot_booking_end = db.Column(db.DateTime, nullable=False)
    instructions = db.Column(db.Text, nullable=True)
    course = db.relationship('Course', back_populates='exams')
    rubrics = db.relationship('ExamRubric', back_populates='exam')
    slots = db.relationship('ExamSlot', back_populates='exam')
    bookings = db.relationship('Booking', back_populates='exam')
    assigned_examiners = db.relationship('ExamExaminer', back_populates='exam')



class ExamRubric(db.Model):
    __tablename__ = 'exam_rubrics'

    rubric_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam_details.exam_id'), nullable=False)
    criterion_name = db.Column(db.String(255), nullable=False)
    maximum_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255), nullable=True)

    __table_args__ = (db.UniqueConstraint('exam_id', 'criterion_name', name='uq_exam_criterion'),)

    exam = db.relationship('ExamDetails', back_populates='rubrics')
    evaluation_details = db.relationship('EvaluationDetail', back_populates='rubric')


class ExamSlot(db.Model):
    __tablename__ = 'exam_slot'

    slot_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam_details.exam_id'), nullable=False)
    center_id = db.Column(db.Integer, db.ForeignKey('exam_center.center_id'), nullable=True)
    examiner_id = db.Column(db.Integer, db.ForeignKey('examiners.examiner_id'), nullable=False)
    slot_start_time = db.Column(db.DateTime, nullable=False)
    slot_end_time = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='available')
    maximum_students = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    Meeting_link = db.Column(db.String(255), nullable=True)

    __table_args__ = (
        db.CheckConstraint('available_seats >= 0', name='ck_seat_min'),
        db.CheckConstraint('available_seats <= maximum_students', name='ck_seat_max'),
    )

    exam = db.relationship('ExamDetails', back_populates='slots')
    examiner = db.relationship('Examiner', back_populates='slots')
    bookings = db.relationship('Booking', back_populates='slot')
    center = db.relationship('ExamCenter', back_populates='slots')


class Booking(db.Model):
    __tablename__ = 'bookings'

    booking_id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam_details.exam_id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.student_id'), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey('exam_slot.slot_id'), nullable=False)
    booking_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='booked')

    __table_args__ = (db.UniqueConstraint('student_id', 'exam_id', name='uq_student_exam'),)

    exam = db.relationship('ExamDetails', back_populates='bookings')
    slot = db.relationship('ExamSlot', back_populates='bookings')
    student = db.relationship('Student', back_populates='bookings')
    evaluation = db.relationship('Evaluation', back_populates='booking', uselist=False)


class Evaluation(db.Model):
    __tablename__ = 'evaluations'

    evaluation_id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('bookings.booking_id'), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('students.student_id'), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey('examiners.examiner_id'), nullable=False)
    total_marks = db.Column(db.Float, nullable=False)
    remarks = db.Column(db.String(255), nullable=True)
    evaluation_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')

    booking = db.relationship('Booking', back_populates='evaluation')
    student = db.relationship('Student', back_populates='evaluations')
    examiner = db.relationship('Examiner', back_populates='evaluations')
    details = db.relationship('EvaluationDetail', back_populates='evaluation')


class EvaluationDetail(db.Model):
    __tablename__ = 'evaluation_details'

    evaluation_detail_id = db.Column(db.Integer, primary_key=True)
    evaluation_id = db.Column(db.Integer, db.ForeignKey('evaluations.evaluation_id'), nullable=False)
    rubric_id = db.Column(db.Integer, db.ForeignKey('exam_rubrics.rubric_id'), nullable=False)
    marks_obtained = db.Column(db.Float, nullable=False)
    remarks = db.Column(db.String(255), nullable=True)

    __table_args__ = (db.UniqueConstraint('evaluation_id', 'rubric_id', name='uq_evaluation_rubric'),)

    evaluation = db.relationship('Evaluation', back_populates='details')
    rubric = db.relationship('ExamRubric', back_populates='evaluation_details')
