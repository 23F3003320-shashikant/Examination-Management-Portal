from datetime import datetime

from models.model import (
    db, User, Examiner, Student, Course, ExamCenter, ExamDetails,
    ExamRubric, ExamSlot, Booking, Evaluation, EvaluationDetail, ExamExaminer
)

from models.seed import seed_data

from flask import Flask, jsonify, request
from flask_cors import CORS

from flask_jwt_extended import (
    JWTManager, create_access_token, get_jwt_identity, jwt_required, get_jwt
)


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["JWT_SECRET_KEY"] = "JWT-SECRET-KEY"

db.init_app(app)
jwt = JWTManager(app)
CORS(app)


def make_token(user):
    role = user.role.lower()
    return create_access_token(
        identity=user.email_id,
        additional_claims={"role": role}
    )


def current_identity():
    email_id = get_jwt_identity()
    role = get_jwt().get("role")
    return email_id, role



# ---------------------------------------------- AUTH ----------------------------------------------

@app.route('/', methods=["GET"])
def home():
    return jsonify("home page"), 200


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json(silent=True) or {}

    name = (data.get('name') or '').strip()
    username = (data.get('username') or '').strip()
    email_id = (data.get('email_id') or '').strip().lower()
    password = data.get('password') or ''
    course_id = data.get('course_id')
    contact_number = data.get('contact_number')

    if not all([name, username, email_id, password, course_id, contact_number]):
        return jsonify({'message': 'all required fields must be filled'}), 400

    if '@' not in email_id:
        return jsonify({'message': 'invalid email'}), 400

    if User.query.filter_by(email_id=email_id).first():
        return jsonify({'message': 'email_id already registered'}), 409

    if User.query.filter_by(username=username).first():
        return jsonify({'message': 'username already taken'}), 409

    course = Course.query.get(course_id)
    if not course:
        return jsonify({'message': 'course not found'}), 404
    if course.status != 'active':
        return jsonify({'message': 'course is not active'}), 400

    try:
        # TODO (end): password hash karke save karna
        user = User(username=username, email_id=email_id, password=password, role='student')
        student = Student(user=user, name=name, course_id=course_id, contact_number=contact_number)

        db.session.add(student)   # user bhi saath me save ho jata hai
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'registration failed'}), 500

    return jsonify({
        'message': 'registration successful',
        'student_id': student.student_id,
        'user_id': user.user_id
    }), 201


@app.route('/login', methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email_id = (data.get("email_id") or '').strip().lower()
    password = data.get("password")

    if not email_id or not password:
        return jsonify({"message": "email id and password required"}), 400

    user = User.query.filter_by(email_id=email_id).first()

    # TODO (end): check_password_hash use karna
    if not user or user.password != password:
        return jsonify({"message": "invalid email or password"}), 401

    role = user.role.lower()
    token = make_token(user)
    return jsonify({
        "message": f"{role} login successful",
        "token": token, "role": role,
        "user_id": user.user_id, "email_id": user.email_id
    }), 200


@app.route('/me', methods=['GET'])
@jwt_required()
def me():
    token_email, _ = current_identity()
    user = User.query.filter_by(email_id=token_email).first()

    if user is None:
        return jsonify({'message': 'user not found'}), 404

    data = {
        'email_id': user.email_id,
        'username': user.username,
        'user_id': user.user_id,
        'role': user.role
    }

    if user.role == 'student':
        student = Student.query.filter_by(user_id=user.user_id).first()
        if student:
            data.update({
                'student_id': student.student_id,
                'name': student.name,
                'contact': student.contact_number,
                'course_id': student.course_id,
                'course_name': student.course.course_name
            })

    elif user.role == 'examiner':
        examiner = Examiner.query.filter_by(user_id=user.user_id).first()
        if examiner:
            data.update({
                'examiner_id': examiner.examiner_id,
                'name': examiner.name,
                'department': examiner.department,
                'contact': examiner.contact_number
            })

    return jsonify(data), 200


@app.route('/profile', methods=['PUT'])
@jwt_required()
def profile():
    email_id, _ = current_identity()
    data = request.get_json(silent=True) or {}

    name = data.get('name')
    contact_number = data.get('contact_number')
    password = data.get('password')

    user = User.query.filter_by(email_id=email_id).first()
    if user is None:
        return jsonify({'message': 'user not found'}), 404

    p = None
    if user.role == 'student':
        p = user.student
    elif user.role == 'examiner':
        p = user.examiner

    if (name or contact_number) and p is None:
        return jsonify({'message': 'this account has no profile to update'}), 400

    if name:
        p.name = name
    if contact_number:
        p.contact_number = contact_number
    if password:
        user.password = password

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'update failed'}), 500

    return jsonify({'message': 'update successful'}), 200


# ---------------------------------------------- ADMIN ----------------------------------------------

@app.route('/admin/dashboard', methods=['GET'])
@jwt_required()
def admin_dashboard():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin can access'}), 403

    data = {
        'total_courses': Course.query.count(),
        'total_exams': ExamDetails.query.count(),
        'total_students': Student.query.count(),
        'total_examiner': Examiner.query.count(),
        'total_slots': ExamSlot.query.count(),
        'total_booking': Booking.query.count()
    }
    return jsonify(data), 200


# ----- Courses -----

@app.route('/admin/courses', methods=['GET'])
@jwt_required()
def list_course():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'admin access only'}), 403

    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    query = Course.query

    if search:
        like = f"%{search}%"
        query = query.filter(
            Course.course_name.ilike(like) |
            Course.course_code.ilike(like) |
            Course.course_department.ilike(like)
        )
    if status:
        query = query.filter_by(status=status)

    courses = query.all()
    return jsonify([{
        'course_id': c.course_id,
        'course_code': c.course_code,
        'course_name': c.course_name,
        'course_department': c.course_department,
        'description': c.description,
        'status': c.status
    } for c in courses]), 200


@app.route('/admin/courses', methods=['POST'])
@jwt_required()
def create_course():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'admin access only'}), 403

    data = request.get_json(silent=True) or {}

    course_code = (data.get('course_code') or '').strip().upper()
    course_name = (data.get('course_name') or '').strip()
    course_department = (data.get('course_department') or '').strip()
    description = data.get('description')

    if not all([course_code, course_name, course_department]):
        return jsonify({'message': 'course_code, course_name and course_department are required'}), 400
    if len(course_code) > 10:
        return jsonify({'message': 'course_code must be 10 characters or less'}), 400
    if Course.query.filter_by(course_code=course_code).first():
        return jsonify({'message': 'course_code already exists'}), 409

    # naya course_id: CRS001, CRS002 ... (delete hone par bhi repeat nahi hoga)
    n = Course.query.count() + 1
    while Course.query.get(f"CRS{n:03d}"):
        n += 1

    course = Course(
        course_id=f"CRS{n:03d}", course_code=course_code, course_name=course_name,
        course_department=course_department, description=description
    )

    try:
        db.session.add(course)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not create course'}), 500

    return jsonify({
        'message': 'course created',
        'course_id': course.course_id,
        'course_code': course.course_code,
        'course_name': course.course_name,
        'course_department': course.course_department,
        'description': course.description
    }), 201


@app.route('/admin/courses/<course_id>', methods=['GET'])
@jwt_required()
def get_course(course_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    course = Course.query.get(course_id)
    if not course:
        return jsonify({'message': 'course not found'}), 404

    data = {
        'course_id': course.course_id,
        'course_code': course.course_code,
        'course_name': course.course_name,
        'course_department': course.course_department,
        'description': course.description,
        'status': course.status,
        'total_students': len(course.students),
        'total_exams': len(course.exams)
    }
    return jsonify(data), 200


@app.route('/admin/courses/<course_id>', methods=['PUT'])
@jwt_required()
def update_course(course_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'admin access only'}), 403

    course = Course.query.get(course_id)
    if not course:
        return jsonify({'message': 'course not found'}), 404

    data = request.get_json(silent=True) or {}

    code = (data.get('course_code') or course.course_code).strip().upper()
    if len(code) > 10:
        return jsonify({'message': 'course_code must be 10 characters or less'}), 400

    other = Course.query.filter_by(course_code=code).first()
    if other and other.course_id != course.course_id:
        return jsonify({'message': 'course_code already exists'}), 409

    status = data.get('status', course.status)
    if status not in ('active', 'inactive'):
        return jsonify({'message': 'status must be active or inactive'}), 400

    course.course_code = code
    course.course_name = (data.get('course_name') or course.course_name).strip()
    course.course_department = (data.get('course_department') or course.course_department).strip()
    course.description = data.get('description', course.description)
    course.status = status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not update course'}), 500

    course_data = {
        'course_id': course.course_id,
        'course_code': course.course_code,
        'course_name': course.course_name,
        'course_department': course.course_department,
        'description': course.description,
        'status': course.status,
        'total_students': len(course.students),
        'total_exams': len(course.exams)
    }
    return jsonify({'message': 'course updated', 'course': course_data}), 200


@app.route('/admin/courses/<course_id>', methods=['DELETE'])
@jwt_required()
def delete_course(course_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    course = Course.query.get(course_id)
    if not course:
        return jsonify({'message': 'course not found'}), 404

    try:
        # students ya exams hain to delete nahi, sirf inactive
        if course.students or course.exams:
            course.status = 'inactive'
            db.session.commit()
            return jsonify({'message': 'course has students or exams, so it was set to inactive instead of deleted'}), 200

        db.session.delete(course)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not delete course'}), 500

    return jsonify({'message': 'course deleted successfully'}), 200


# ----- Exams -----

@app.route('/admin/exams', methods=['GET'])
@jwt_required()
def get_exams():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    exam_type = request.args.get('exam_type', '').strip()
    exam_mode = request.args.get('exam_mode', '').strip()
    course_id = request.args.get('course_id', '').strip()

    query = ExamDetails.query

    if search:
        like = f'%{search}%'
        query = query.filter(
            ExamDetails.exam_name.ilike(like) |
            ExamDetails.course_id.ilike(like)
        )
    if status:
        query = query.filter_by(status=status)
    if exam_type:
        query = query.filter_by(exam_type=exam_type)
    if exam_mode:
        query = query.filter_by(exam_mode=exam_mode)
    if course_id:
        query = query.filter_by(course_id=course_id)

    exams = query.all()

    exam_data = [{
        'exam_id': exam.exam_id,
        'course_id': exam.course_id,
        'exam_name': exam.exam_name,
        'exam_type': exam.exam_type,
        'exam_mode': exam.exam_mode,
        'status': exam.status,
        'duration': exam.duration,
        'max_marks': exam.max_marks,
        'weighted_marks': exam.Weighted_marks,
        'slot_created_start': exam.slot_created_start.isoformat(),
        'slot_created_end': exam.slot_created_end.isoformat(),
        'slot_booking_start': exam.slot_booking_start.isoformat(),
        'slot_booking_end': exam.slot_booking_end.isoformat()
    } for exam in exams]

    return jsonify({'total_exam': len(exams), 'exam_details': exam_data}), 200


@app.route('/admin/exams', methods=['POST'])
@jwt_required()
def create_exams():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    data = request.get_json(silent=True) or {}

    course_id = data.get('course_id')
    exam_name = (data.get('exam_name') or '').strip()
    exam_type = data.get('exam_type')
    exam_mode = data.get('exam_mode')
    duration = data.get('duration')
    max_marks = data.get('max_marks')
    Weighted_marks = data.get('Weighted_marks')

    slot_created_start = data.get('slot_created_start')
    slot_created_end = data.get('slot_created_end')
    slot_booking_start = data.get('slot_booking_start')
    slot_booking_end = data.get('slot_booking_end')

    if not all([course_id, exam_name, exam_type, exam_mode,
                duration, max_marks, Weighted_marks, slot_created_start,
                slot_created_end, slot_booking_start, slot_booking_end]):
        return jsonify({'message': 'all fields are required'}), 400

    if exam_type not in ('Viva', 'Practical', 'Project Demo', 'Assessment'):
        return jsonify({'message': 'exam_type must be Viva, Practical, Project Demo or Assessment'}), 400

    if exam_mode not in ('online', 'offline'):
        return jsonify({'message': 'exam_mode must be online or offline'}), 400

    course = Course.query.get(course_id)
    if not course:
        return jsonify({'message': 'course not found'}), 404
    if course.status != 'active':
        return jsonify({'message': 'course is not active'}), 400

    if ExamDetails.query.filter_by(course_id=course_id, exam_name=exam_name).first():
        return jsonify({'message': 'exam already exists in this course'}), 409

    try:
        duration = int(duration)
        max_marks = int(max_marks)
        Weighted_marks = float(Weighted_marks)
    except (TypeError, ValueError):
        return jsonify({'message': 'duration, max_marks and Weighted_marks must be numbers'}), 400
    if duration <= 0 or max_marks <= 0 or Weighted_marks <= 0:
        return jsonify({'message': 'duration, max_marks and Weighted_marks must be positive'}), 400

    try:
        created_start = datetime.fromisoformat(slot_created_start)
        created_end = datetime.fromisoformat(slot_created_end)
        booking_start = datetime.fromisoformat(slot_booking_start)
        booking_end = datetime.fromisoformat(slot_booking_end)
    except (TypeError, ValueError):
        return jsonify({'message': 'dates must be like 2026-10-01T09:00:00'}), 400

    if created_end <= created_start:
        return jsonify({'message': 'slot_created_end must be after slot_created_start'}), 400
    if booking_end <= booking_start:
        return jsonify({'message': 'slot_booking_end must be after slot_booking_start'}), 400

    exam = ExamDetails(
        course_id=course_id, exam_name=exam_name, exam_type=exam_type, exam_mode=exam_mode,
        status='Draft', duration=duration, max_marks=max_marks, Weighted_marks=Weighted_marks,
        slot_created_start=created_start, slot_created_end=created_end,
        slot_booking_start=booking_start, slot_booking_end=booking_end
    )

    try:
        db.session.add(exam)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'exam could not be created'}), 500

    return jsonify({
        'message': 'exam created successfully',
        'course_id': course_id,
        'exam_id': exam.exam_id,
        'exam_name': exam.exam_name,
        'status': exam.status
    }), 201


@app.route('/admin/exams/<int:exam_id>', methods=['GET'])
@jwt_required()
def get_exam_details(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404

    rubrics = [{
        'rubric_id': r.rubric_id,
        'criterion_name': r.criterion_name,
        'maximum_marks': r.Maximum_marks,
        'weightage': r.weightage,
        'description': r.description
    } for r in exam.rubrics]

    data = {
        'exam_id': exam.exam_id,
        'course_id': exam.course_id,
        'exam_name': exam.exam_name,
        'exam_type': exam.exam_type,
        'exam_mode': exam.exam_mode,
        'status': exam.status,
        'duration': exam.duration,
        'max_marks': exam.max_marks,
        'weighted_marks': exam.Weighted_marks,
        'slot_created_start': exam.slot_created_start.isoformat(),
        'slot_created_end': exam.slot_created_end.isoformat(),
        'slot_booking_start': exam.slot_booking_start.isoformat(),
        'slot_booking_end': exam.slot_booking_end.isoformat(),
        'rubrics': rubrics,
        'total_slots': len(exam.slots),
        'total_bookings': len(exam.bookings)
    }
    return jsonify(data), 200


@app.route('/admin/exams/<int:exam_id>', methods=['PUT'])
@jwt_required()
def update_exam(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404

    data = request.get_json(silent=True) or {}

    exam_name = (data.get('exam_name') or exam.exam_name).strip()
    exam_type = data.get('exam_type', exam.exam_type)
    exam_mode = data.get('exam_mode', exam.exam_mode)

    if exam_type not in ('Viva', 'Practical', 'Project Demo', 'Assessment'):
        return jsonify({'message': 'invalid exam_type'}), 400
    if exam_mode not in ('online', 'offline'):
        return jsonify({'message': 'exam_mode must be online or offline'}), 400

    try:
        duration = int(data.get('duration', exam.duration))
        max_marks = int(data.get('max_marks', exam.max_marks))
        Weighted_marks = float(data.get('Weighted_marks', exam.Weighted_marks))
    except (TypeError, ValueError):
        return jsonify({'message': 'duration, max_marks and Weighted_marks must be numbers'}), 400
    if duration <= 0 or max_marks <= 0 or Weighted_marks <= 0:
        return jsonify({'message': 'numbers must be positive'}), 400

    try:
        created_start = datetime.fromisoformat(data['slot_created_start']) if 'slot_created_start' in data else exam.slot_created_start
        created_end = datetime.fromisoformat(data['slot_created_end']) if 'slot_created_end' in data else exam.slot_created_end
        booking_start = datetime.fromisoformat(data['slot_booking_start']) if 'slot_booking_start' in data else exam.slot_booking_start
        booking_end = datetime.fromisoformat(data['slot_booking_end']) if 'slot_booking_end' in data else exam.slot_booking_end
    except (TypeError, ValueError):
        return jsonify({'message': 'dates must be like 2026-10-01T09:00:00'}), 400

    if created_end <= created_start:
        return jsonify({'message': 'slot_created_end must be after slot_created_start'}), 400
    if booking_end <= booking_start:
        return jsonify({'message': 'slot_booking_end must be after slot_booking_start'}), 400

    if exam.bookings and (
        max_marks != exam.max_marks or
        created_start != exam.slot_created_start or created_end != exam.slot_created_end or
        booking_start != exam.slot_booking_start or booking_end != exam.slot_booking_end
    ):
        return jsonify({'message': 'bookings exist, marks and dates cannot be changed'}), 409

    other = ExamDetails.query.filter_by(course_id=exam.course_id, exam_name=exam_name).first()
    if other and other.exam_id != exam.exam_id:
        return jsonify({'message': 'exam name already exists in this course'}), 409

    exam.exam_name = exam_name
    exam.exam_type = exam_type
    exam.exam_mode = exam_mode
    exam.duration = duration
    exam.max_marks = max_marks
    exam.Weighted_marks = Weighted_marks
    exam.slot_created_start = created_start
    exam.slot_created_end = created_end
    exam.slot_booking_start = booking_start
    exam.slot_booking_end = booking_end

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'exam could not be updated'}), 500

    return jsonify({'message': 'exam updated successfully'}), 200


@app.route('/admin/exams/<int:exam_id>/status', methods=['PUT'])
@jwt_required()
def update_exam_status(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404

    data = request.get_json(silent=True) or {}
    new_status = data.get('status')

    status_flow = ['Draft', 'Slot Creation', 'Booking Open', 'Closed', 'Completed']

    if new_status not in status_flow:
        return jsonify({'message': 'status must be one of ' + ', '.join(status_flow)}), 400

    if exam.status not in status_flow:
        return jsonify({'message': 'current status is invalid, fix the data first'}), 409

    if status_flow.index(new_status) != status_flow.index(exam.status) + 1:
        return jsonify({'message': f'cannot move from {exam.status} to {new_status}'}), 409

    if exam.status == 'Draft' and not exam.rubrics:
        return jsonify({'message': 'add rubrics before opening slot creation'}), 409

    exam.status = new_status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not update status'}), 500

    return jsonify({'message': 'status updated', 'status': exam.status}), 200





if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)