from datetime import datetime, timedelta
import math, os, redis

from models.model import (
    db, User, Examiner, Student, Course, ExamCenter, ExamDetails,
    ExamRubric, ExamSlot, Booking, Evaluation, EvaluationDetail, ExamExaminer
)
from models.seed import seed_data

from flask import Flask, jsonify, request, Response
from flask_cors import CORS
from flask_caching import Cache
from sqlalchemy.exc import IntegrityError

from flask_jwt_extended import (
    JWTManager, create_access_token, get_jwt_identity, jwt_required, get_jwt
)

from werkzeug.security import check_password_hash


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "dev-only-secret-change-me-32chars-min")

app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(hours=2)

CACHE_REDIS_URL = os.environ.get('CACHE_REDIS_URL', 'redis://localhost:6379/0')
cache_type = os.environ.get('CACHE_TYPE', 'RedisCache')
if cache_type == 'RedisCache':
    try:
        redis.Redis.from_url(CACHE_REDIS_URL, socket_connect_timeout=1).ping()
    except Exception:
        print('WARNING: Redis is not running, so caching is turned OFF. Start Redis to enable it.')
        cache_type = 'NullCache'

app.config['CACHE_TYPE'] = cache_type
app.config['CACHE_REDIS_URL'] = CACHE_REDIS_URL
app.config['CACHE_DEFAULT_TIMEOUT'] = 60
app.config['CACHE_KEY_PREFIX'] = 'emp_'




jwt = JWTManager(app)
CORS(app)
cache= Cache(app)
db.init_app(app)

#------------------------------------------HELPER FUNCTIONS-------------------------------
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


def current_student():
    email_id, role = current_identity()
    if role != 'student':
        return None, (jsonify({'message':'only student access'}), 403)
    user = User.query.filter_by(email_id=email_id).first()
    student = user.student if user else None
    if not student:
        return None, (jsonify({'message': 'student profile not found'}), 404)
    if student.status != 'active':
        return None, (jsonify({'message':'student is not active'}), 403)
    return student, None


def current_examiner():
    email_id, role = current_identity()
    if role != 'examiner':
        return None, (jsonify({'message':'only examiner access'}), 403)
    user = User.query.filter_by(email_id=email_id).first()
    examiner= user.examiner if user else None
    if not examiner:
        return None, (jsonify({'message': 'examiner profile not found'}), 404)
    if examiner.status != 'active':
        return None, (jsonify({'message':'examiner is not active'}), 403)
    return examiner, None

def rubric_totals(exam):
    total_marks = sum(r.maximum_marks for r in exam.rubrics)
    total_weightage = round(sum(r.weightage for r in exam.rubrics), 2)
    return total_marks, total_weightage

def parse_marks(exam, marks_list):
    if not isinstance(marks_list, list) or not marks_list:
        return None, None, 'marks must be a non-empty list'
    
    rubrics = {r.rubric_id: r  for r in exam.rubrics}
    if  not rubrics:
        return None, None, 'this exam has no rubrics'
    
    items, seen, total = [], set(), 0.0
    for item in marks_list:
        if not isinstance(item, dict):
            return None, None, 'each marks entry must be an object'
        try:
            rubric_id = int(item.get('rubric_id'))
            marks_obtained = float(item.get('marks_obtained'))
        except (TypeError, ValueError):
            return None, None, 'rubric_id and marks_obtained must be numbers'

        rubric= rubrics.get(rubric_id)
        if rubric is None:
            return None, None, f'rubric {rubric_id} does not belong to this exam'
        if rubric_id in seen:
            return None, None, f'rubric {rubric_id} is repeated'
        if not math.isfinite(marks_obtained) or marks_obtained < 0 or marks_obtained > rubric.maximum_marks:
            return None, None, f'marks for {rubric.criterion_name} must be between 0 and {rubric.maximum_marks}'

        item_remarks = (item.get('remarks') or '').strip()
        if len(item_remarks) > 255:
            return None, None, 'remarks must be 255 characters or less'

        seen.add(rubric_id)
        total += marks_obtained
        items.append((rubric, marks_obtained, item_remarks or None))

    if seen != set(rubrics):
        missing = [rubrics[i].criterion_name for i in rubrics if i not in seen]
        return None, None, 'marks missing for: ' + ', '.join(missing)

    return items, round(total, 2), None


def user_cache_key(*args, **kwargs):
    email_id, role = current_identity()
    query = '&'.join(f'{k}={v}' for k, v in sorted(request.args.items(multi=True)))
    return f'{role}:{email_id}:{request.path}?{query}'

def cache_only_ok(response):
    status = response[1] if isinstance(response, tuple) else getattr(response, 'status_code', 200)
    return status == 200

def cached_view(timeout=60):
    return cache.cached(timeout=timeout, make_cache_key=user_cache_key,
                        response_filter=cache_only_ok, response_hit_indication=True)

NO_CLEAR_PATHS = {'/login', '/student/export'}

@app.after_request
def clear_cache_after_write(response):
    if request.method in ('POST', 'PUT', 'PATCH', 'DELETE') and response.status_code < 400 \
            and request.path not in NO_CLEAR_PATHS:
        try:
            cache.clear()
        except Exception as e:
            app.logger.warning('cache clear failed: %s', e)
    return response

# ---------------------------------------------- AUTHENTICATION ----------------------------------------------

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
    
    if contact_number is not None:
        contact_number = str(contact_number).strip()
        if len(contact_number) != 10:      
            return jsonify({'message': 'contact_number must be 10 characters'}), 400
    
    try:
        user = User(username=username, email_id=email_id, password=password, role='student')
        student = Student(user=user, name=name, course_id=course_id, contact_number=contact_number)

        db.session.add(student)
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

    if not user or not check_password_hash(user.password, password):
        return jsonify({"message": "invalid email or password"}), 401
    if user.role == 'student' and user.student and user.student.status != 'active':
        return jsonify({'message': 'account is inactive'}), 403
    if user.role == 'examiner' and user.examiner and user.examiner.status != 'active':
        return jsonify({'message': 'account is inactive'}), 403
    

    role = user.role.lower()
    token = make_token(user)
    return jsonify({
        "message": f"{role} login successful",
        "token": token, "role": role,
        "user_id": user.user_id, "email_id": user.email_id
    }), 200


@app.route('/courses', methods=['GET'])
@cache.cached(timeout=300, query_string=True, response_filter=cache_only_ok)
def public_courses():
    courses = Course.query.filter_by(status='active').order_by(Course.course_name).all()
 
    return jsonify({
        'total_courses': len(courses),
        'courses': [{
            'course_id': c.course_id,
            'course_code': c.course_code,
            'course_name': c.course_name,
            'course_department': c.course_department
        } for c in courses]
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
        contact_number = str(contact_number).strip()
        if len(contact_number) != 10:   
            return jsonify({'message': 'contact_number must be 10 characters'}), 400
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


# ---------------------------------------------- ADMIN: COURSES ----------------------------------------------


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


# ---------------------------------------------- ADMIN: EXAMS ----------------------------------------------

@app.route('/admin/exams', methods=['GET'])
@jwt_required()
@cached_view(30)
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
        'weighted_marks': exam.weighted_marks,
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
    weighted_marks = data.get('weighted_marks')
    instructions = (data.get('instructions') or '').strip()
    
    if len(instructions) > 1000:
        return jsonify({'message': 'instructions must be 1000 characters or less'}), 400

    slot_created_start = data.get('slot_created_start')
    slot_created_end = data.get('slot_created_end')
    slot_booking_start = data.get('slot_booking_start')
    slot_booking_end = data.get('slot_booking_end')

    if not all([course_id, exam_name, exam_type, exam_mode,
                duration, max_marks, weighted_marks, slot_created_start,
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
        weighted_marks = float(weighted_marks)
    except (TypeError, ValueError):
        return jsonify({'message': 'duration, max_marks and weighted_marks must be numbers'}), 400
    if duration <= 0 or max_marks <= 0 or weighted_marks <= 0:
        return jsonify({'message': 'duration, max_marks and weighted_marks must be positive'}), 400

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
        status='Draft', duration=duration, max_marks=max_marks, weighted_marks=weighted_marks,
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
        'maximum_marks': r.maximum_marks,
        'weightage': r.weightage,
        'description': r.description
    } for r in exam.rubrics]

    data = {
        'exam_id': exam.exam_id,
        'course_id': exam.course_id,
        'exam_name': exam.exam_name,
        'exam_type': exam.exam_type,
        'exam_mode': exam.exam_mode,
        'instructions': exam.instructions,
        'status': exam.status,
        'duration': exam.duration,
        'max_marks': exam.max_marks,
        'weighted_marks': exam.weighted_marks,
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
    instructions = (data.get('instructions', exam.instructions) or '').strip() or None

    if len(instructions) > 1000:
        return jsonify({'message': 'instructions must be 1000 characters or less'}), 400

    if exam_type not in ('Viva', 'Practical', 'Project Demo', 'Assessment'):
        return jsonify({'message': 'invalid exam_type'}), 400
    if exam_mode not in ('online', 'offline'):
        return jsonify({'message': 'exam_mode must be online or offline'}), 400

    try:
        duration = int(data.get('duration', exam.duration))
        max_marks = int(data.get('max_marks', exam.max_marks))
        weighted_marks = float(data.get('weighted_marks', exam.weighted_marks))
    except (TypeError, ValueError):
        return jsonify({'message': 'duration, max_marks and weighted_marks must be numbers'}), 400
    if duration <= 0 or max_marks <= 0 or weighted_marks <= 0:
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
    exam.instructions = instructions
    exam.duration = duration
    exam.max_marks = max_marks
    exam.weighted_marks = weighted_marks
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
    
    if exam.status == 'Slot Creation' and new_status == 'Booking Open':
        total_marks, total_weightage = rubric_totals(exam)
        if total_marks != exam.max_marks:
            return jsonify({'message': f'rubric marks total is {total_marks}, it must be {exam.max_marks}'}), 409

        if total_weightage != 100:
            return jsonify({'message': f'rubric weightage total is {total_weightage}, it must be 100'}), 409
    
    if exam.status == 'Closed' and new_status == 'Completed':
        pending = [b for b in exam.bookings if b.status == 'booked']
        if pending:
            return jsonify({'message': f'{len(pending)} evaluations are still pending'}), 409

    exam.status = new_status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not update status'}), 500

    return jsonify({'message': 'status updated', 'status': exam.status}), 200


@app.route('/admin/exams/<int:exam_id>', methods=['DELETE'])
@jwt_required()
def delete_exam(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404

    if exam.slots or exam.bookings:
        return jsonify({'message':'exam has slots or bookings, it cannot be deleted'}), 409
    
    try:
        for r in exam.rubrics:
            db.session.delete(r)

        for r in exam.assigned_examiners:
            db.session.delete(r)

        db.session.delete(exam)
        db.session.commit()

    except Exception as e:
        db.session.rollback()
        print(e)
        return jsonify({'message':'exam could not be deleted'}), 500

    return jsonify({'message':'exam deleted successfully'}), 200



# ---------------------------------------------- ADMIN: RUBRICS ----------------------------------------------

@app.route('/admin/exams/<int:exam_id>/rubrics', methods=['POST'])
@jwt_required()
def create_rubrics(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403
    
    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404

    data = request.get_json(silent=True) or {}

    criterion_name = (data.get('criterion_name') or '').strip()
    maximum_marks = data.get('maximum_marks')
    weightage = data.get('weightage')
    description = data.get('description')

    if not all([criterion_name, maximum_marks, weightage]):
        return jsonify({'message': 'all fields are required'}), 400
    
    try:
        maximum_marks = int(maximum_marks)
        weightage = float(weightage)
    except (TypeError, ValueError):
        return jsonify({'message':'maximum marks and weightage must be numbers'}), 400

    if maximum_marks <=0 or weightage <=0:
        return jsonify({'message':'maximum marks and weightage must be positive numbers'}), 400
    
    if exam.status not in ('Draft', 'Slot Creation'):
        return jsonify({'message':'rubrics can be created only in Draft or Slot Creation'}), 409
    
    if any(r.criterion_name.lower() == criterion_name.lower() for r in exam.rubrics):
        return jsonify({'message': 'criterion_name already exists for this exam'}), 409

    current_marks, current_weightage = rubric_totals(exam)
    if current_marks + maximum_marks > exam.max_marks:
        return jsonify({'message': f'adding this rubric exceeds exam max_marks of {exam.max_marks}'}), 400

    if round(current_weightage + weightage, 2) > 100:
        return jsonify({'message': 'adding this rubric exceeds total weightage of 100'}), 400
    
    try:
        rubric = ExamRubric(
            exam_id=exam_id,
            criterion_name=criterion_name,
            maximum_marks=maximum_marks,
            weightage=weightage,
            description=description
        )

        db.session.add(rubric)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message':'rubric could not be created'}), 500

    total_marks, total_weightage = rubric_totals(exam)

    
    return jsonify({'message':'rubric created successfully',
                    'rubric_id': rubric.rubric_id,
                    'total_marks': total_marks,
                    'total_weightage': total_weightage,
                    }), 201


@app.route('/admin/exams/<int:exam_id>/rubrics', methods=['GET'])
@jwt_required()
@cached_view(30)
def get_rubrics(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403
    
    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404

    rubrics=[{'rubric_id' : r.rubric_id,
             'criterion_name' : r.criterion_name,
             'maximum_marks' : r.maximum_marks,
             'weightage' : r.weightage,
             'description' : r.description
            } for r in exam.rubrics]

    total_marks, total_weightage = rubric_totals(exam)

    return jsonify({'exam_id':exam.exam_id, 
                    'exam_name':exam.exam_name,
                    'exam_max_marks':exam.max_marks,
                    'total_marks':total_marks,
                    'total_weightage':total_weightage,
                    'total_rubrics': len(rubrics),
                    'rubrics': rubrics}), 200



@app.route('/admin/rubrics/<int:rubric_id>', methods=['PUT'])
@jwt_required()
def update_rubrics(rubric_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    rubric = ExamRubric.query.get(rubric_id)

    if not rubric:
        return jsonify({'message': 'rubric not found'}), 404
    exam = rubric.exam
    if exam.status not in ('Draft', 'Slot Creation'):
        return jsonify({'message':'rubrics can be updated only in Draft or Slot Creation'}), 409
    if rubric.evaluation_details:
        return jsonify({'message':'rubric cannot be updated, evaluation details exist'}), 409
    
    data = request.get_json(silent=True) or {}

    criterion_name = (data.get('criterion_name') or rubric.criterion_name).strip()
    description = data.get('description', rubric.description)

    try:
        maximum_marks = int(data.get('maximum_marks', rubric.maximum_marks))
        weightage = float(data.get('weightage', rubric.weightage))
    except (TypeError, ValueError):
        return jsonify({'message' : 'maximum_marks and weightage must be number'}), 400

    if not criterion_name or maximum_marks <= 0 or weightage <= 0:
        return jsonify({'message':'criterion_name, maximum_marks and weightage are required and must be positive'}), 400

    other = [r for r in exam.rubrics if r.rubric_id != rubric.rubric_id]

    if any (r.criterion_name.lower() == criterion_name.lower() for r in other):
        return jsonify({'message': 'criterion_name already exists for this exam'}), 409

    if sum(r.maximum_marks for r in other) + maximum_marks > exam.max_marks:
        return jsonify({'message': f'updating this rubric exceeds exam max_marks of {exam.max_marks}'}), 400

    if round(sum(r.weightage for r in other) + weightage, 2) > 100:
        return jsonify({'message': 'updating this rubric exceeds total weightage of 100'}), 400
    
    rubric.criterion_name = criterion_name
    rubric.maximum_marks = maximum_marks
    rubric.weightage = weightage
    rubric.description = description
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message':'rubric could not be updated'}), 500
    
    total_marks, total_weightage = rubric_totals(exam)
    
    return jsonify({'message':'rubric updated successfully',
                    'rubric_id': rubric.rubric_id,
                    'total_marks': total_marks,
                    'total_weightage': total_weightage}), 200



@app.route('/admin/rubrics/<int:rubric_id>', methods=['DELETE'])
@jwt_required()
def delete_rubrics(rubric_id):

    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    rubric = ExamRubric.query.get(rubric_id)
    if not rubric:
        return jsonify({'message': 'rubric not found'}), 404

    if rubric.exam.status not in('Draft', 'Slot Creation'):
        return jsonify({'message':'rubrics can be deleted only in Draft or Slot Creation'}), 409
    
    if rubric.evaluation_details:
        return jsonify({'message':'rubric cannot be deleted, evaluation details exist'}), 409

    try:
        db.session.delete(rubric)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message':'rubric could not be deleted'}), 500
    
    return jsonify({'message':'rubric deleted successfully'}), 200
    
# ---------------------------------------------- ADMIN: EXAMINER ----------------------------------------------

@app.route('/admin/examiners', methods=['POST'])
@jwt_required()
def create_examiner():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    data = request.get_json(silent=True) or {}

    name = (data.get('name') or '').strip()
    username = (data.get('username') or '').strip()
    email_id = (data.get('email_id') or '').strip().lower()
    password = data.get('password') or ''
    department = (data.get('department') or '').strip()
    contact_number = data.get('contact_number') or None

    if not all([name, username, email_id, password, department]):
        return jsonify({'message': 'name, username, email_id, password and department are required'}), 400

    if '@' not in email_id:
        return jsonify({'message': 'invalid email'}), 400

    if contact_number is not None:
        contact_number = str(contact_number).strip()
        if len(contact_number) != 10:      
            return jsonify({'message': 'contact_number must be 10 characters'}), 400

    if User.query.filter_by(email_id=email_id).first():
            return jsonify({'message': 'email_id already registered'}), 409
    
    if User.query.filter_by(username=username).first():
        return jsonify({'message': 'username already taken'}), 409
    try:
        user = User(username=username, email_id=email_id, password=password, role='examiner')
        examiner = Examiner(user=user, name=name, department=department, contact_number=contact_number)

        db.session.add(examiner)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'examiner could not be created'}), 500

    return jsonify({
        'message': 'examiner created successfully',
        'examiner_id': examiner.examiner_id,
        'user_id': user.user_id
    }), 201


@app.route('/admin/examiners', methods=['GET'])
@jwt_required()
def get_examiners():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    search = request.args.get('search', '').strip()
    department = request.args.get('department', '').strip()
    status = request.args.get('status', '').strip()

    # join isliye ki email aur username (User table) me bhi search ho sake
    query = Examiner.query.join(User, Examiner.user_id == User.user_id)

    if search:
        like = f'%{search}%'
        query = query.filter(
            Examiner.name.ilike(like) |
            Examiner.department.ilike(like) |
            User.email_id.ilike(like) |
            User.username.ilike(like)
        )
    # dhyan: join ke baad filter_by(...) User pe lagta hai, isliye yahan filter(...) use kiya
    if department:
        query = query.filter(Examiner.department.ilike(department))
    if status:
        query = query.filter(Examiner.status == status)

    examiners = query.all()

    examiner_data = [{
        'examiner_id': e.examiner_id,
        'user_id': e.user_id,
        'name': e.name,
        'username': e.user.username,
        'email_id': e.user.email_id,
        'department': e.department,
        'contact_number': e.contact_number,
        'status': e.status,
        'total_exams': len(e.assigned_exams),
        'total_slots': len(e.slots)
    } for e in examiners]

    return jsonify({'total_examiner': len(examiners), 'examiner_details': examiner_data}), 200


@app.route('/admin/examiners/<int:examiner_id>', methods=['GET'])
@jwt_required()
def get_examiner_details(examiner_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    examiner = Examiner.query.get(examiner_id)
    if not examiner:
        return jsonify({'message': 'examiner not found'}), 404

    assigned_exams = [{
        'exam_id': a.exam.exam_id,
        'exam_name': a.exam.exam_name,
        'exam_status': a.exam.status
    } for a in examiner.assigned_exams]

    return jsonify({
        'examiner_id': examiner.examiner_id,
        'user_id': examiner.user_id,
        'name': examiner.name,
        'username': examiner.user.username,
        'email_id': examiner.user.email_id,
        'department': examiner.department,
        'contact_number': examiner.contact_number,
        'status': examiner.status,
        'assigned_exams': assigned_exams,
        'total_slots': len(examiner.slots)
    }), 200


@app.route('/admin/examiners/<int:examiner_id>', methods=['PUT'])
@jwt_required()
def update_examiner(examiner_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    examiner = Examiner.query.get(examiner_id)
    if not examiner:
        return jsonify({'message': 'examiner not found'}), 404

    data = request.get_json(silent=True) or {}
    name = (data.get('name') or examiner.name).strip()
    department = (data.get('department') or examiner.department).strip()
    contact_number = data.get('contact_number', examiner.contact_number)
    status = data.get('status', examiner.status)

    if status not in ('active', 'inactive'):
        return jsonify({'message': 'status must be active or inactive'}), 400

    if contact_number is not None:
        contact_number = str(contact_number).strip()
        if len(contact_number) != 10:
            return jsonify({'message': 'contact_number must be 10 characters'}), 400

    examiner.name = name
    examiner.department = department
    examiner.contact_number = contact_number
    examiner.status = status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'examiner could not be updated'}), 500

    message = 'examiner updated successfully'
    if status == 'inactive':
        upcoming = [s for s in examiner.slots if s.status in ('available', 'full')]
        if upcoming:
            message += f', but {len(upcoming)} upcoming slots still belong to this examiner'

    return jsonify({'message': message}), 200

# ---------------------------------------------- ASSIGN EXAMINER TO EXAM ----------------------------------------------

@app.route('/admin/exams/<int:exam_id>/examiners', methods=['POST'])
@jwt_required()
def assign_examiner(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404

    data = request.get_json(silent=True) or {}
    examiner_id = data.get('examiner_id')

    if not examiner_id:
        return jsonify({'message': 'examiner_id is required'}), 400
    try:
        examiner_id = int(examiner_id)
    except (TypeError, ValueError):
        return jsonify({'message': 'examiner_id must be a number'}), 400

    examiner = Examiner.query.get(examiner_id)
    if not examiner:
        return jsonify({'message': 'examiner not found'}), 404
    if examiner.status != 'active':
        return jsonify({'message': 'examiner is not active'}), 400

    if exam.status in ('Closed', 'Completed'):
        return jsonify({'message': 'examiner cannot be assigned to a Closed or Completed exam'}), 409

    if ExamExaminer.query.filter_by(exam_id=exam_id, examiner_id=examiner_id).first():
        return jsonify({'message': 'examiner is already assigned to this exam'}), 409

    try:
        db.session.add(ExamExaminer(exam_id=exam_id, examiner_id=examiner_id))
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'examiner could not be assigned'}), 500

    return jsonify({'message': 'examiner assigned successfully'}), 201


@app.route('/admin/exams/<int:exam_id>/examiners/<int:examiner_id>', methods=['DELETE'])
@jwt_required()
def remove_examiner_from_exam(exam_id, examiner_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    link = ExamExaminer.query.filter_by(exam_id=exam_id, examiner_id=examiner_id).first()
    if not link:
        return jsonify({'message': 'this examiner is not assigned to this exam'}), 404

    # is examiner ne is exam ke slots banaye hon to hatane se slots orphan ho jayenge
    if ExamSlot.query.filter_by(exam_id=exam_id, examiner_id=examiner_id).first():
        return jsonify({'message': 'examiner has slots for this exam, it cannot be removed'}), 409

    try:
        db.session.delete(link)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'examiner could not be removed'}), 500

    return jsonify({'message': 'examiner removed from exam successfully'}), 200

# ---------------------------------------------- EXAMINER ----------------------------------------------

    
@app.route('/examiner/dashboard', methods=['GET'])
@jwt_required()
def examiner_dashboard():
    examiner, error = current_examiner()
    if error:
        return error

    return jsonify({
        'total_assigned_exams': len(examiner.assigned_exams),
        'total_slots': len(examiner.slots),
        'total_booked_students': sum(1 for slot in examiner.slots for booking in slot.bookings if booking.status == 'booked'),
        'pending_evaluations': sum(1 for slot in examiner.slots for booking in slot.bookings if booking.status == 'booked' and booking.evaluation is None)
    }), 200

# ---------------------------------------------- EXAMINER: EXAMS ----------------------------------------------

@app.route('/examiner/exams', methods=['GET'])
@jwt_required()
@cached_view(30)
def examiner_exams():
    examiner, error = current_examiner()
    if error:
        return error

    status_filter = request.args.get('status', '').strip()
    exams = []
    for link in examiner.assigned_exams:
        exam = link.exam
        if status_filter and exam.status != status_filter:
            continue
        slots = [slot for slot in examiner.slots if slot.exam_id == exam.exam_id]
        booked_count = sum(1 for slot in slots for b in slot.bookings if b.status == 'booked')
        exams.append({
            'exam_id': exam.exam_id,
            'exam_name': exam.exam_name,
            'exam_type': exam.exam_type,
            'exam_mode': exam.exam_mode,
            'status': exam.status,
            'slot_count': len(slots),
            'booked_students': booked_count
        })

    return jsonify({'total_exams': len(exams), 'exams': exams}), 200

@app.route('/examiner/exams/<int:exam_id>/status', methods=['PUT'])
@jwt_required()
def examiner_update_exam_status(exam_id):
    examiner, error = current_examiner()
    if error:
        return error

    exam = ExamDetails.query.get(exam_id)
    if not exam or not any(link.exam_id == exam.exam_id for link in examiner.assigned_exams):
        return jsonify({'message': 'exam not found'}), 404

    data = request.get_json(silent=True) or {}
    if data.get('status') != 'Completed':
        return jsonify({'message': 'examiner can only mark an exam as Completed'}), 400
    if exam.status != 'Closed':
        return jsonify({'message': f'exam must be Closed first, current status is {exam.status}'}), 409

    pending = [b for b in exam.bookings if b.status == 'booked']
    if pending:
        return jsonify({'message': f'{len(pending)} evaluations are still pending'}), 409

    exam.status = 'Completed'
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not update status'}), 500
    return jsonify({'message': 'exam marked as completed', 'status': exam.status}), 200

# ---------------------------------------------- EXAMINER:RUBRICS ----------------------------------------------


@app.route('/examiner/exams/<int:exam_id>/rubrics', methods=['GET'])
@jwt_required()
@cached_view(30)
def examiner_exam_rubrics(exam_id):
    examiner, error = current_examiner()
    if error:
        return error

    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404
    if not any(link.exam_id == exam_id for link in examiner.assigned_exams):
        return jsonify({'message': 'exam is not assigned to this examiner'}), 403

    rubrics = [{
        'rubric_id': r.rubric_id,
        'criterion_name': r.criterion_name,
        'maximum_marks': r.maximum_marks,
        'weightage': r.weightage,
        'description': r.description
    } for r in exam.rubrics]

    total_marks, total_weightage = rubric_totals(exam)

    return jsonify({
        'exam_id': exam.exam_id,
        'exam_name': exam.exam_name,
        'exam_max_marks': exam.max_marks,
        'total_marks': total_marks,
        'total_weightage': total_weightage,
        'total_rubrics': len(rubrics),
        'rubrics': rubrics
    }), 200

# ---------------------------------------------- EXAMINER: SLOTS ----------------------------------------------


@app.route('/examiner/slots', methods=['POST'])
@jwt_required()
def examiner_create_slot():
    examiner, error = current_examiner()
    if error:
        return error

    data = request.get_json(silent=True) or {}
    exam_id = data.get('exam_id')
    slot_start_time = data.get('slot_start_time')
    slot_end_time = data.get('slot_end_time')
    maximum_students = data.get('maximum_students')
    center_id = data.get('center_id') or None
    meeting_link = data.get('meeting_link')

    if not all([exam_id, slot_start_time, slot_end_time, maximum_students]):
        return jsonify({'message': 'exam_id, slot_start_time, slot_end_time and maximum_students are required'}), 400

    try:
        exam_id = int(exam_id)
        maximum_students = int(maximum_students)
    except (TypeError, ValueError):
        return jsonify({'message': 'maximum_students must be an integer'}), 400
    if maximum_students <= 0:
        return jsonify({'message': 'maximum_students must be positive'}), 400

    try:
        slot_start_time = datetime.fromisoformat(slot_start_time)
        slot_end_time = datetime.fromisoformat(slot_end_time)
    except (TypeError, ValueError):
        return jsonify({'message': 'dates must be like 2026-10-01T09:00:00'}), 400
    if slot_end_time <= slot_start_time:
        return jsonify({'message': 'slot_end_time must be after slot_start_time'}), 400
    
    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404
    if not any(link.exam_id == exam.exam_id for link in examiner.assigned_exams):
        return jsonify({'message': 'exam is not assigned to this examiner'}), 403

    if exam.status != 'Slot Creation':
        return jsonify({'message': 'slots can be created only when exam status is Slot Creation'}), 409
    
    if not (exam.slot_created_start <= datetime.now() <= exam.slot_created_end):
        return jsonify({'message': 'slot creation period is not active for this exam'}), 409
    
    if exam.exam_mode == 'online' and not meeting_link:
        return jsonify({'message': 'meeting_link is required for online exams'}), 400
    
    if center_id:
        center = ExamCenter.query.get(center_id)
        if not center:
            return jsonify({'message': 'center not found'}), 404
        if center.status != 'active':
            return jsonify({'message': 'center is not active'}), 400

        if maximum_students > center.capacity:
            return jsonify({'message': f'maximum_students exceeds center capacity of {center.capacity}'}), 400

    other_slots = ExamSlot.query.filter_by(examiner_id=examiner.examiner_id).filter(ExamSlot.status != 'cancelled').all()
    for slot in other_slots:
        if slot.slot_start_time < slot_end_time and slot.slot_end_time > slot_start_time:
            return jsonify({'message': f'slot overlaps with existing slot {slot.slot_id}'}), 409

    exam_slot = ExamSlot(
        exam_id=exam_id,
        examiner_id=examiner.examiner_id,
        slot_start_time=slot_start_time,
        slot_end_time=slot_end_time,
        maximum_students=maximum_students,
        available_seats=maximum_students,
        center_id=center_id,
        Meeting_link=meeting_link,
        status='available'
    )

    try:
        db.session.add(exam_slot)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'slot could not be created'}), 500

    return jsonify({
        'message': 'slot created successfully', 'slot_id': exam_slot.slot_id,
          'available_seats': exam_slot.available_seats}), 201


@app.route('/examiner/slots', methods=['GET'])
@jwt_required()
@cached_view(30)
def examiner_get_slots():
    examiner, error = current_examiner()
    if error:
        return error
    
    exam_id_filter = request.args.get('exam_id', '').strip()
    status_filter = request.args.get('status', '').strip()

    query = ExamSlot.query.filter_by(examiner_id=examiner.examiner_id)

    if exam_id_filter:
        query = query.filter_by(exam_id=exam_id_filter)
    if status_filter:
        query = query.filter_by(status=status_filter)

    slots = query.all()

    slot_data = []
    for slot in slots:
        booked_count = sum(1 for booking in slot.bookings if booking.status == 'booked')
        slot_data.append({
            'slot_id': slot.slot_id,
            'exam_id': slot.exam_id,
            'exam_name': slot.exam.exam_name,
            'slot_start_time': slot.slot_start_time.isoformat(),
            'slot_end_time': slot.slot_end_time.isoformat(),
            'maximum_students': slot.maximum_students,
            'available_seats': slot.available_seats,
            'status': slot.status,
            'booked_count': booked_count
        })

    return jsonify({'total_slots': len(slots), 'slots': slot_data}), 200


@app.route('/examiner/slots/<int:slot_id>', methods=['PUT'])
@jwt_required()
def examiner_update_slot(slot_id):
    examiner, error = current_examiner()
    if error:
        return error
    
    slot = ExamSlot.query.get(slot_id)
    if not slot:
        return jsonify({'message': 'slot not found'}), 404
    if slot.examiner_id != examiner.examiner_id:
        return jsonify({'message': 'slot does not belong to this examiner'}), 403
    
    if slot.exam.status != 'Slot Creation':
        return jsonify({'message':'exam status must be Slot Creation to update slot'}), 409  
    if slot.status in ('completed', 'cancelled'):
        return jsonify({'message': f'a {slot.status} slot cannot be updated'}), 409
    
    data = request.get_json(silent=True) or {}
    slot_start_time = data.get('slot_start_time', slot.slot_start_time.isoformat())
    slot_end_time = data.get('slot_end_time', slot.slot_end_time.isoformat())
    maximum_students = data.get('maximum_students', slot.maximum_students)
    center_id = data.get('center_id', slot.center_id) or None
    meeting_link = data.get('meeting_link', slot.Meeting_link)

    if slot.exam.exam_mode == 'online' and not meeting_link:
        return jsonify({'message': 'meeting_link is required for online exams'}), 400

    try:
        slot_start_time = datetime.fromisoformat(slot_start_time)
        slot_end_time = datetime.fromisoformat(slot_end_time)
    except (TypeError, ValueError):
        return jsonify({'message': 'dates must be like 2026-10-01T09:00:00'}), 400
    
    try:
        maximum_students = int(maximum_students)
    except (TypeError, ValueError):
        return jsonify({'message': 'maximum_students must be an integer'}), 400

    if maximum_students <= 0:
        return jsonify({'message': 'maximum_students must be positive'}), 400

    if slot_end_time <= slot_start_time:
        return jsonify({'message': 'slot_end_time must be after slot_start_time'}), 400

    booked_count = sum(1 for booking in slot.bookings if booking.status == 'booked')
    
    if maximum_students < booked_count:
        return jsonify({'message': f'maximum_students cannot be less than already booked students ({booked_count})'}), 400

    new_available_seats = maximum_students - booked_count

    if center_id:
        center = ExamCenter.query.get(center_id)
        if not center:
            return jsonify({'message': 'center not found'}), 404
        if center.status != 'active':
            return jsonify({'message': 'center is not active'}), 400

        if maximum_students > center.capacity:
            return jsonify({'message': f'maximum_students exceeds center capacity of {center.capacity}'}), 400

    other_slots = ExamSlot.query.filter_by(examiner_id=examiner.examiner_id).filter(ExamSlot.slot_id != slot.slot_id).filter(ExamSlot.status != 'cancelled').all()
    for other in other_slots:
        if other.slot_start_time < slot_end_time and other.slot_end_time > slot_start_time:
            return jsonify({'message': f'slot overlaps with existing slot {other.slot_id}'}), 409
        
        
    slot.slot_start_time = slot_start_time
    slot.slot_end_time = slot_end_time
    slot.maximum_students = maximum_students
    slot.available_seats = new_available_seats
    slot.status = 'full' if new_available_seats == 0 else 'available'
    slot.Meeting_link = meeting_link
    slot.center_id = center_id

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'slot could not be updated'}), 500

    return jsonify({'message': 'slot updated successfully',
                    'slot_id': slot.slot_id,
                    'available_seats': slot.available_seats,
                    'status': slot.status
                    }), 200


@app.route('/examiner/slots/<int:slot_id>', methods=['DELETE'])
@jwt_required()
def examiner_delete_slot(slot_id):
    examiner, error = current_examiner()
    if error:
        return error
    slot = ExamSlot.query.get(slot_id)
    if not slot:
        return jsonify({'message': 'slot not found'}), 404
    if slot.examiner_id != examiner.examiner_id:
        return jsonify({'message': 'slot does not belong to this examiner'}), 403
    
    if slot.exam.status != 'Slot Creation':
        return jsonify({'message':'exam status must be Slot Creation to delete slot'}), 409
    if slot.status in ('completed', 'cancelled'):
        return jsonify({'message': f'a {slot.status} Slot cannot be deleted'}), 409
    
    booked_count = sum(1 for booking in slot.bookings)
    
    try:
        if booked_count > 0:
            slot.status = 'cancelled'
        else:
            db.session.delete(slot)   
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({'message': 'slot could not be deleted'}), 500

    message = 'slot cancelled' if booked_count > 0 else 'slot deleted'
    return jsonify({'message': message}), 200
 
@app.route('/examiner/slots/<int:slot_id>/students', methods=['GET'])
@jwt_required()
def examiner_slot_students(slot_id):
    examiner, error = current_examiner()
    if error:
        return error
    
    slot = ExamSlot.query.get(slot_id)
    if not slot:
        return jsonify({'message': 'slot not found'}), 404
    if slot.examiner_id != examiner.examiner_id:
        return jsonify({'message': 'slot does not belong to this examiner'}), 403

    students = []
    for booking in slot.bookings:
        if booking.status == 'cancelled':
            continue
        student = booking.student
        students.append({
            'booking_id': booking.booking_id,
            'student_id': student.student_id,
            'name': student.name,
            'booking_status': booking.status,
            'evaluated': booking.evaluation is not None
        })

    return jsonify({
        'slot_id': slot.slot_id,
        'exam_id': slot.exam_id,
        'exam_name': slot.exam.exam_name,
        'total_students': len(students),
        'students': students
    }), 200


@app.route('/examiner/bookings', methods=['GET'])
@jwt_required()
def examiner_get_bookings():
    examiner, error = current_examiner()
    if error:
        return error
 
    status_filter = request.args.get('status', '').strip()
    exam_id = request.args.get('exam_id', '').strip()
 
    if status_filter and status_filter not in ('booked', 'completed', 'cancelled'):
        return jsonify({'message': 'status must be booked, completed or cancelled'}), 400
    if exam_id and not exam_id.isdigit():
        return jsonify({'message': 'exam_id must be a number'}), 400
 
    query = (Booking.query
             .join(ExamSlot, Booking.slot_id == ExamSlot.slot_id)
             .filter(ExamSlot.examiner_id == examiner.examiner_id))
 
    if status_filter:
        query = query.filter(Booking.status == status_filter)
    else:
        query = query.filter(Booking.status != 'cancelled')
    if exam_id:
        query = query.filter(Booking.exam_id == int(exam_id))
 
    bookings = query.order_by(ExamSlot.slot_start_time).all()
 
    return jsonify({
        'total_bookings': len(bookings),
        'bookings': [{
            'booking_id': b.booking_id,
            'slot_id': b.slot_id,
            'student_id': b.student_id,
            'student_name': b.student.name,
            'exam_id': b.exam_id,
            'exam_name': b.exam.exam_name,
            'exam_status': b.exam.status,
            'slot_start_time': b.slot.slot_start_time.isoformat(),
            'slot_end_time': b.slot.slot_end_time.isoformat(),
            'booking_status': b.status,
            'evaluated': b.evaluation is not None,
            'evaluation_id': b.evaluation.evaluation_id if b.evaluation else None,
            'evaluation_status': b.evaluation.status if b.evaluation else None,
            'can_evaluate': b.status == 'booked' and b.exam.status == 'Closed' and b.evaluation is None
        } for b in bookings]
    }), 200

# ---------------------------------------------- EXAMINER: EVALUATION (BOOKING) ----------------------------------------------
@app.route('/examiner/bookings/<int:booking_id>/evaluate', methods=['POST'])
@jwt_required()
def examiner_evaluate_booking(booking_id):
    examiner, error = current_examiner()
    if error:
        return error

    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({'message': 'booking not found'}), 404
    if booking.slot.examiner_id != examiner.examiner_id:
        return jsonify({'message': 'booking does not belong to this examiner'}), 403
    if booking.status != 'booked':
        return jsonify({'message': f'a {booking.status} booking cannot be evaluated'}), 409
    if booking.evaluation is not None:
        return jsonify({'message': 'this booking is already evaluated'}), 409

    exam = booking.exam
    if exam.status != 'Closed':
        return jsonify({'message': 'evaluation is allowed only when exam status is Closed'}), 409

    data = request.get_json(silent=True) or {}
    remarks = (data.get('remarks') or '').strip()
    if len(remarks) > 255:
        return jsonify({'message': 'remarks must be 255 characters or less'}), 400

    items, total, message = parse_marks(exam, data.get('marks'))
    if message:
        return jsonify({'message': message}), 400

    try:
        evaluation = Evaluation(
            booking_id=booking.booking_id,
            student_id=booking.student_id,
            examiner_id=examiner.examiner_id,
            total_marks=total,
            remarks=remarks or None,
            evaluation_date=datetime.now(),
            status='completed'
        )
        db.session.add(evaluation)
        db.session.flush()

        for rubric, marks_obtained, item_remarks in items:
            db.session.add(EvaluationDetail(
                evaluation_id=evaluation.evaluation_id,
                rubric_id=rubric.rubric_id,
                marks_obtained=marks_obtained,
                remarks=item_remarks
            ))

        booking.status = 'completed'
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'evaluation could not be saved'}), 500

    return jsonify({
        'message': 'evaluation submitted successfully',
        'evaluation_id': evaluation.evaluation_id,
        'total_marks': evaluation.total_marks,
        'exam_max_marks': exam.max_marks
    }), 201


@app.route('/examiner/evaluations/<int:evaluation_id>', methods=['PUT'])
@jwt_required()
def examiner_update_evaluation(evaluation_id):
    examiner, error = current_examiner()
    if error:
        return error

    evaluation = Evaluation.query.get(evaluation_id)
    if not evaluation:
        return jsonify({'message': 'evaluation not found'}), 404
    if evaluation.examiner_id != examiner.examiner_id:
        return jsonify({'message': 'evaluation does not belong to this examiner'}), 403
    if evaluation.status == 'published':
        return jsonify({'message': 'published evaluation cannot be changed'}), 409

    data = request.get_json(silent=True) or {}
    remarks = data.get('remarks', evaluation.remarks)
    if remarks is not None:
        remarks = str(remarks).strip()
        if len(remarks) > 255:
            return jsonify({'message': 'remarks must be 255 characters or less'}), 400

    exam = evaluation.booking.exam
    new_items = None
    if 'marks' in data:
        new_items, total, message = parse_marks(exam, data.get('marks'))
        if message:
            return jsonify({'message': message}), 400

    try:
        if new_items is not None:
            by_rubric = {d.rubric_id: d for d in evaluation.details}
            for rubric, marks_obtained, item_remarks in new_items:
                detail = by_rubric.get(rubric.rubric_id)
                if detail:
                    detail.marks_obtained = marks_obtained
                    detail.remarks = item_remarks
                else:
                    db.session.add(EvaluationDetail(
                        evaluation_id=evaluation.evaluation_id,
                        rubric_id=rubric.rubric_id,
                        marks_obtained=marks_obtained,
                        remarks=item_remarks
                    ))
            evaluation.total_marks = total

        evaluation.remarks = remarks
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'evaluation could not be updated'}), 500

    return jsonify({'message': 'evaluation updated successfully', 'total_marks': evaluation.total_marks}), 200

@app.route('/examiner/slots/<int:slot_id>/complete', methods=['PUT'])
@jwt_required()
def examiner_complete_slot(slot_id):
    examiner, error = current_examiner()
    if error:
        return error

    slot = ExamSlot.query.get(slot_id)
    if not slot:
        return jsonify({'message': 'slot not found'}), 404
    if slot.examiner_id != examiner.examiner_id:
        return jsonify({'message': 'slot does not belong to this examiner'}), 403
    if slot.status in ('completed', 'cancelled'):
        return jsonify({'message': f'a {slot.status} slot cannot be completed'}), 409

    pending = [b for b in slot.bookings if b.status == 'booked']
    if pending:
        return jsonify({'message': f'{len(pending)} students are not evaluated yet'}), 409

    slot.status = 'completed'

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'slot could not be completed'}), 500

    return jsonify({'message': 'slot marked as completed'}), 200

 #--------------------------------------- STUDENT: EXAMS --------------------------------------------------

@app.route('/student/exams', methods=['GET'])
@jwt_required()
@cached_view(60)
def student_exams():
    student, error = current_student() 
    if error:
        return error
    
    search = request.args.get('search', '').strip()
    exam_type = request.args.get('exam_type', '').strip()
    exam_mode = request.args.get('exam_mode', '').strip()
    status = request.args.get('status', '').strip()

    if exam_type and exam_type not in ('Viva', 'Practical', 'Project Demo', 'Assessment'):
        return jsonify({'message': 'exam_type must be Viva, Practical, Project Demo and Assessment'}), 400

    if exam_mode and exam_mode not in ('online', 'offline'):
        return jsonify({'message': 'exam_mode must be online or offline'}), 400
    
    query = ExamDetails.query.filter(ExamDetails.course_id == student.course_id, ExamDetails.status != 'Draft')

    if search:
        like = f"%{search}%"
        query = query.filter(ExamDetails.exam_name.ilike(like)) 
    if exam_type:
        query = query.filter_by(exam_type=exam_type)
    if exam_mode:
        query = query.filter_by(exam_mode=exam_mode)
    if status:
        query = query.filter_by(status=status)

    exam= query.all()

    booked_exam_ids = {b.exam_id for b in student.bookings if b.status in ('booked', 'completed')}

    return jsonify({
        'total_exams': len(exam),
        'exams': [{
            'exam_id': e.exam_id,
            'exam_name': e.exam_name,
            'exam_type': e.exam_type,
            'exam_mode': e.exam_mode,
            'status': e.status,
            'duration': e.duration,
            'max_marks': e.max_marks,
            'booking_start': e.slot_booking_start.isoformat() if e.slot_booking_start else None,
            'booking_end': e.slot_booking_end.isoformat() if e.slot_booking_end else None,
            'already_booked':e.exam_id in booked_exam_ids
        } for e in exam]
    }), 200


@app.route('/student/exams/<int:exam_id>', methods=['GET'])
@jwt_required()
@cached_view(60)
def get_student_exam(exam_id):
    student, error = current_student() 
    if error:
        return error
    
    exam = ExamDetails.query.filter(ExamDetails.exam_id==exam_id,
                                       ExamDetails.course_id==student.course.course_id,
                                       ExamDetails.status!='Draft').first()
    if not exam:
        return jsonify({'message':'exam not found'}), 404
    
    rubrics=[{ 'criterion_name':r.criterion_name,
              'maximum_marks':r.maximum_marks,
              'weightage': r.weightage,
              'description':r.description
    } for r in exam.rubrics]

    already_booked = any(b.exam_id == exam.exam_id and b.status in ('booked' , 'completed') for b in student.bookings)

    return jsonify({'exam_id': exam.exam_id,
                    'course_id': exam.course_id,
                    'exam_name': exam.exam_name,
                    'exam_type': exam.exam_type,
                    'exam_mode': exam.exam_mode,
                    'instructions': exam.instructions,
                    'status': exam.status,
                    'duration':exam.duration,
                    'max_marks': exam.max_marks,
                    'weighted_marks': exam.weighted_marks,
                    'booking_start':exam.slot_booking_start.isoformat(),
                    'booking_end': exam.slot_booking_end.isoformat(),
                    'rubrics': rubrics,
                    'already_booked':already_booked
                    }), 200
    
# ---------------------------------------------- STUDENT: EXAMS ----------------------------------------------


@app.route('/student/exams/<int:exam_id>/slots', methods=['GET'])
@jwt_required()
@cached_view(30)
def get_student_slots(exam_id):
    student, error = current_student() 
    if error:
        return error
    
    exam = ExamDetails.query.filter(ExamDetails.exam_id==exam_id,
                                    ExamDetails.course_id==student.course.course_id,
                                   ExamDetails.status!='Draft').first()
    if not exam:
        return jsonify({'message':'exam not found'}), 404

    slots = ExamSlot.query.filter(ExamSlot.exam_id == exam_id,
                               ExamSlot.status == 'available',
                               ExamSlot.available_seats > 0).all()

    data=[{"slot_id": slot.slot_id,
            "examiner_name": slot.examiner.name,
            "start": slot.slot_start_time.isoformat(),
            "end": slot.slot_end_time.isoformat(),
            "available_seats": slot.available_seats,
            "meeting_link": slot.Meeting_link,
            "center": slot.center.center_name if slot.center else None,
            } for slot in slots]

    return jsonify({'exam_id':exam.exam_id, 'exam_status':exam.status, 'total_slots':len(data), 'slots': data}), 200


@app.route('/student/slots', methods=['GET'])
@jwt_required()
@cached_view(30)
def get_student_all_slots():
    student, error = current_student()
    if error:
        return error
 
    exam_id = request.args.get('exam_id', '').strip()
    if exam_id and not exam_id.isdigit():
        return jsonify({'message': 'exam_id must be a number'}), 400
 
    query = (ExamSlot.query
             .join(ExamDetails, ExamSlot.exam_id == ExamDetails.exam_id)
             .filter(ExamDetails.course_id == student.course_id,
                     ExamDetails.status == 'Booking Open',
                     ExamSlot.status == 'available',
                     ExamSlot.available_seats > 0))
    if exam_id:
        query = query.filter(ExamSlot.exam_id == int(exam_id))
 
    slots = query.order_by(ExamSlot.slot_start_time).all()
 
    booked_exam_ids = {b.exam_id for b in student.bookings if b.status in ('booked', 'completed')}
 
    return jsonify({
        'total_slots': len(slots),
        'slots': [{
            'slot_id': s.slot_id,
            'exam_id': s.exam_id,
            'exam_name': s.exam.exam_name,
            'exam_type': s.exam.exam_type,
            'exam_mode': s.exam.exam_mode,
            'examiner_name': s.examiner.name,
            'slot_start_time': s.slot_start_time.isoformat(),
            'slot_end_time': s.slot_end_time.isoformat(),
            'maximum_students': s.maximum_students,
            'available_seats': s.available_seats,
            'status': s.status,
            'meeting_link': s.Meeting_link,
            'center': s.center.center_name if s.center else None,
            'already_booked': s.exam_id in booked_exam_ids
        } for s in slots]
    }), 200


# ---------------------------------------------- STUDENT: BOOKING ----------------------------------------------

@app.route('/student/bookings', methods=['POST'])
@jwt_required()
def create_booking():
    student, error = current_student() 
    if error:
        return error
    
    data = request.get_json(silent=True) or {}
    slot_id = data.get('slot_id')

    try:
        slot_id = int(slot_id)
    except (TypeError, ValueError):
        return jsonify({'message': 'slot_id must be integer'}), 400
    
    slot=ExamSlot.query.get(slot_id)
    
    if not slot:
        return jsonify({'message': 'slot not found'}), 404

    exam = slot.exam

    if exam.course_id != student.course_id:
        return jsonify({'message': 'this exam does not belong to your course'}), 403
   
    if exam.status != 'Booking Open':
        return jsonify({'message': 'booking is not open for this exam'}), 409

    right_now = datetime.now()
    if right_now < exam.slot_booking_start or right_now > exam.slot_booking_end:
        return jsonify({'message': 'booking period is not active for this exam'}), 409
    
    if slot.status != 'available':
        return jsonify({'message': f'slot is {slot.status}'}), 409

    existing = Booking.query.filter_by(student_id=student.student_id, exam_id=exam.exam_id).first()
    if existing and existing.status in ('booked', 'completed'):
        return jsonify({'message': 'you already have a booking for this exam'}), 409
    
    now = datetime.now()

    try:
        updated = ExamSlot.query.filter(
            ExamSlot.slot_id == slot_id,
            ExamSlot.status == 'available',
            ExamSlot.available_seats > 0
        ).update({ExamSlot.available_seats: ExamSlot.available_seats - 1}, synchronize_session=False)

        if updated == 0:
            db.session.rollback()
            return jsonify({'message': 'slot is full'}), 409

        if existing:
            existing.slot_id = slot_id
            existing.status = 'booked'
            existing.booking_date = now
            booking = existing
        else:
            booking = Booking(exam_id=exam.exam_id, student_id=student.student_id,
                                slot_id=slot_id, booking_date=now, status='booked')
            db.session.add(booking)

        db.session.flush()
        db.session.refresh(slot)
        if slot.available_seats == 0:
            slot.status = 'full'

        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'you already have a booking for this exam'}), 409
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'booking could not be created'}), 500

    return jsonify({
        'message': 'slot booked successfully',
        'booking_id': booking.booking_id,
        'slot_id': slot_id,
        'available_seats': slot.available_seats
    }), 201


@app.route('/student/bookings/<int:booking_id>', methods=['DELETE'])
@jwt_required()
def cancel_booking(booking_id):
    student, error = current_student()
    if error:
        return error
    
    booking = Booking.query.get(booking_id)
    if not booking or booking.student_id != student.student_id:
        return jsonify({'message': 'booking not found'}), 404
    if booking.status != 'booked':
        return jsonify({'message': f'a {booking.status} booking cannot be cancelled'}), 409

    exam = booking.exam
    if exam.status != 'Booking Open' or datetime.now() > exam.slot_booking_end:
        return jsonify({'message': 'booking deadline has passed, cancellation is not allowed'}), 409

    slot = booking.slot
    if slot.status in ('completed', 'cancelled'):
        return jsonify({'message': f'booking of a {slot.status} slot cannot be cancelled'}), 409

    try:
        ExamSlot.query.filter(ExamSlot.slot_id == slot.slot_id).update(
            {ExamSlot.available_seats: ExamSlot.available_seats + 1}, synchronize_session=False)
        db.session.refresh(slot)
        if slot.status == 'full' and slot.available_seats > 0:
            slot.status = 'available'

        booking.status = 'cancelled'
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'booking could not be cancelled'}), 500

    return jsonify({'message': 'booking cancelled successfully', 'available_seats': slot.available_seats}), 200


@app.route('/student/bookings', methods=['GET'])
@jwt_required()
def get_student_bookings():
    student, error = current_student()
    if error:
        return error

    status_filter = request.args.get('status', '').strip()
    if status_filter and status_filter not in ('booked', 'cancelled', 'completed'):
        return jsonify({'message': 'status must be booked, cancelled or completed'}), 400

    query = Booking.query.filter(Booking.student_id == student.student_id)
    if status_filter:
        query = query.filter(Booking.status == status_filter)

    bookings = query.order_by(Booking.booking_date.desc()).all()

    return jsonify({
        'total_bookings': len(bookings),
        'bookings': [{
            'booking_id': b.booking_id,
            'exam_id': b.exam_id,
            'exam_name': b.exam.exam_name,
            'slot_id': b.slot_id,
            'slot_start_time': b.slot.slot_start_time.isoformat(),
            'slot_end_time': b.slot.slot_end_time.isoformat(),
            'examiner_name': b.slot.examiner.name,
            'status': b.status,
            'booking_date': b.booking_date.isoformat()
        } for b in bookings]
    }), 200

 
@app.route('/student/bookings/<int:booking_id>', methods=['GET'])
@jwt_required()
def get_student_booking(booking_id):
    student, error = current_student()
    if error:
        return error

    booking = Booking.query.get(booking_id)
    if not booking or booking.student_id != student.student_id:
        return jsonify({'message': 'booking not found'}), 404

    slot = booking.slot
    return jsonify({
        'booking_id': booking.booking_id,
        'status': booking.status,
        'booking_date': booking.booking_date.isoformat(),
        'exam_id': booking.exam_id,
        'exam_name': booking.exam.exam_name,
        'exam_mode': booking.exam.exam_mode,
        'slot_id': slot.slot_id,
        'slot_start_time': slot.slot_start_time.isoformat(),
        'slot_end_time': slot.slot_end_time.isoformat(),
        'examiner_name': slot.examiner.name,
        'meeting_link': slot.Meeting_link,
        'center': slot.center.center_name if slot.center else None
    }), 200

# ---------------------------------------------- STUDENT: RESULTS ----------------------------------------------

@app.route('/student/results', methods=['GET'])
@jwt_required()
def get_student_results():
    student, error = current_student()
    if error:
        return error

    evaluations = Evaluation.query.filter(Evaluation.student_id == student.student_id,
                                          Evaluation.status == 'published').all()

    return jsonify({
        'total_results': len(evaluations),
        'results': [{
            'booking_id': ev.booking_id,
            'exam_id': ev.booking.exam_id,
            'exam_name': ev.booking.exam.exam_name,
            'total_marks': ev.total_marks,
            'max_marks': ev.booking.exam.max_marks,
            'remarks': ev.remarks,
            'evaluation_date': ev.evaluation_date.isoformat()
        } for ev in evaluations]
    }), 200


@app.route('/student/results/<int:booking_id>', methods=['GET'])
@jwt_required()
def get_student_result_detail(booking_id):
    student, error = current_student()
    if error:
        return error

    booking = Booking.query.get(booking_id)
    if not booking or booking.student_id != student.student_id:
        return jsonify({'message': 'result not found'}), 404

    evaluation = booking.evaluation
    if evaluation is None or evaluation.status != 'published':
        return jsonify({'message': 'result not found'}), 404

    return jsonify({
        'booking_id': booking.booking_id,
        'exam_name': booking.exam.exam_name,
        'examiner_name': evaluation.examiner.name,
        'total_marks': evaluation.total_marks,
        'max_marks': booking.exam.max_marks,
        'remarks': evaluation.remarks,
        'marks': [{
            'criterion_name': d.rubric.criterion_name,
            'marks_obtained': d.marks_obtained,
            'maximum_marks': d.rubric.maximum_marks,
            'remarks': d.remarks
        } for d in evaluation.details]
    }), 200

# ---------------------------------------------- STUDENT: DASHBOARD ----------------------------------------------

@app.route('/student/export', methods=['POST'])
@jwt_required()
def student_export():
    student, error = current_student()
    if error:
        return error

    from tasks import export_student_history 
    try:
        export_student_history.apply_async(args=[student.student_id], retry=False)
    except Exception:
        app.logger.exception('export task could not be queued')
        return jsonify({'message': 'export service is not available right now, try again later'}), 503

    return jsonify({'message': f'export started, CSV will be emailed to {student.user.email_id}'}), 202

@app.route('/student/export/download', methods=['GET'])
@jwt_required()
def student_export_download():
    student, error = current_student()
    if error:
        return error

    from tasks import build_history_csv
    result = build_history_csv(student)
    if result is None:
        return jsonify({'message': 'no bookings to export'}), 404

    filename, data, _, _ = result
    return Response(data, mimetype='text/csv',
                    headers={'Content-Disposition': f'attachment; filename="{filename}"'})

@app.route('/student/dashboard', methods=['GET'])
@jwt_required()
def student_dashboard():
    student, error = current_student()
    if error:
        return error

    booked_exam_ids = {b.exam_id for b in student.bookings if b.status in ('booked', 'completed')}

    open_exams = ExamDetails.query.filter(ExamDetails.course_id == student.course_id,
                                          ExamDetails.status == 'Booking Open').all()
    available_exams = [e for e in open_exams if e.exam_id not in booked_exam_ids]
    available_slots = sum(1 for e in available_exams for s in e.slots
                          if s.status == 'available' and s.available_seats > 0)

    now = datetime.now()
    upcoming = [b for b in student.bookings if b.status == 'booked' and b.slot.slot_start_time > now]
    published = Evaluation.query.filter(Evaluation.student_id == student.student_id,
                                        Evaluation.status == 'published').count()

    return jsonify({
        'available_exams': len(available_exams),
        'available_slots': available_slots,
        'upcoming_bookings': [{
            'booking_id': b.booking_id,
            'exam_name': b.exam.exam_name,
            'slot_start_time': b.slot.slot_start_time.isoformat()
        } for b in upcoming],
        'published_results': published
    }), 200


# ---------------------------------------------- ADMIN: STUDENTS ----------------------------------------------


@app.route('/admin/students', methods=['GET'])
@jwt_required()
def admin_get_students():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    search = request.args.get('search', '').strip()
    course_id = request.args.get('course_id', '').strip()
    status = request.args.get('status', '').strip()

    query = Student.query.join(User, Student.user_id == User.user_id)

    if search:
        like = f'%{search}%'
        query = query.filter(Student.name.ilike(like) | User.email_id.ilike(like) | User.username.ilike(like))
    if course_id:
        query = query.filter(Student.course_id == course_id)
    if status:
        query = query.filter(Student.status == status)

    students = query.all()

    return jsonify({
        'total_students': len(students),
        'students': [{
            'student_id': s.student_id,
            'user_id': s.user_id,
            'name': s.name,
            'username': s.user.username,
            'email_id': s.user.email_id,
            'course_id': s.course_id,
            'course_name': s.course.course_name,
            'contact_number': s.contact_number,
            'status': s.status
        } for s in students]
    }), 200


@app.route('/admin/students/<int:student_id>', methods=['GET'])
@jwt_required()
def admin_get_student(student_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    student = Student.query.get(student_id)
    if not student:
        return jsonify({'message': 'student not found'}), 404

    bookings = []
    for b in student.bookings:
        ev = b.evaluation
        bookings.append({
            'booking_id': b.booking_id,
            'exam_name': b.exam.exam_name,
            'slot_start_time': b.slot.slot_start_time.isoformat(),
            'status': b.status,
            'total_marks': ev.total_marks if ev is not None and ev.status == 'published' else None
        })

    return jsonify({
        'student_id': student.student_id,
        'user_id': student.user_id,
        'name': student.name,
        'username': student.user.username,
        'email_id': student.user.email_id,
        'course_id': student.course_id,
        'course_name': student.course.course_name,
        'contact_number': student.contact_number,
        'status': student.status,
        'total_bookings': len(bookings),
        'bookings': bookings
    }), 200


@app.route('/admin/students/<int:student_id>/status', methods=['PUT'])
@jwt_required()
def admin_update_student_status(student_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    student = Student.query.get(student_id)
    if not student:
        return jsonify({'message': 'student not found'}), 404

    data = request.get_json(silent=True) or {}
    status = data.get('status')
    if status not in ('active', 'inactive'):
        return jsonify({'message': 'status must be active or inactive'}), 400

    student.status = status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'student status could not be updated'}), 500

    return jsonify({'message': 'student status updated', 'status': student.status}), 200


# ---------------------------------------------- ADMIN: SLOTS ----------------------------------------------

@app.route('/admin/slots', methods=['GET'])
@jwt_required()
@cached_view(30)
def admin_get_slots():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    exam_id = request.args.get('exam_id', '').strip()
    examiner_id = request.args.get('examiner_id', '').strip()
    status = request.args.get('status', '').strip()
    date_str = request.args.get('date', '').strip()

    query = ExamSlot.query
    if exam_id:
        query = query.filter(ExamSlot.exam_id == exam_id)
    if examiner_id:
        query = query.filter(ExamSlot.examiner_id == examiner_id)
    if status:
        query = query.filter(ExamSlot.status == status)
    if date_str:
        try:
            day = datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            return jsonify({'message': 'date must be like 2026-12-01'}), 400
        query = query.filter(ExamSlot.slot_start_time >= day, ExamSlot.slot_start_time < day + timedelta(days=1))

    slots = query.order_by(ExamSlot.slot_start_time).all()

    return jsonify({
        'total_slots': len(slots),
        'slots': [{
            'slot_id': s.slot_id,
            'exam_id': s.exam_id,
            'exam_name': s.exam.exam_name,
            'examiner_id': s.examiner_id,
            'examiner_name': s.examiner.name,
            'slot_start_time': s.slot_start_time.isoformat(),
            'slot_end_time': s.slot_end_time.isoformat(),
            'maximum_students': s.maximum_students,
            'available_seats': s.available_seats,
            'status': s.status,
            'booked_count': sum(1 for b in s.bookings if b.status == 'booked')
        } for s in slots]
    }), 200


@app.route('/admin/slots/<int:slot_id>/reschedule', methods=['PUT'])
@jwt_required()
def admin_reschedule_slot(slot_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    slot = ExamSlot.query.get(slot_id)
    if not slot:
        return jsonify({'message': 'slot not found'}), 404
    if slot.status in ('completed', 'cancelled'):
        return jsonify({'message': f'a {slot.status} slot cannot be rescheduled'}), 409

    data = request.get_json(silent=True) or {}
    meeting_link = data.get('meeting_link', slot.Meeting_link)

    try:
        slot_start_time = datetime.fromisoformat(data['slot_start_time']) if 'slot_start_time' in data else slot.slot_start_time
        slot_end_time = datetime.fromisoformat(data['slot_end_time']) if 'slot_end_time' in data else slot.slot_end_time
    except (TypeError, ValueError):
        return jsonify({'message': 'dates must be like 2026-10-01T09:00:00'}), 400

    if slot_end_time <= slot_start_time:
        return jsonify({'message': 'slot_end_time must be after slot_start_time'}), 400

    if slot.exam.exam_mode == 'online' and not meeting_link:
        return jsonify({'message': 'meeting_link is required for online exams'}), 400

    other_slots = ExamSlot.query.filter(ExamSlot.examiner_id == slot.examiner_id,
                                        ExamSlot.slot_id != slot.slot_id,
                                        ExamSlot.status != 'cancelled').all()
    for other in other_slots:
        if other.slot_start_time < slot_end_time and other.slot_end_time > slot_start_time:
            return jsonify({'message': f'slot overlaps with existing slot {other.slot_id}'}), 409

    slot.slot_start_time = slot_start_time
    slot.slot_end_time = slot_end_time
    slot.Meeting_link = meeting_link

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'slot could not be rescheduled'}), 500

    return jsonify({'message': 'slot rescheduled successfully'}), 200


@app.route('/admin/slots/<int:slot_id>/examiner', methods=['PUT'])
@jwt_required()
def admin_change_slot_examiner(slot_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    slot = ExamSlot.query.get(slot_id)
    if not slot:
        return jsonify({'message': 'slot not found'}), 404
    if slot.status in ('completed', 'cancelled'):
        return jsonify({'message': f'examiner of a {slot.status} slot cannot be changed'}), 409

    data = request.get_json(silent=True) or {}
    try:
        examiner_id = int(data.get('examiner_id'))
    except (TypeError, ValueError):
        return jsonify({'message': 'examiner_id must be an integer'}), 400

    examiner = Examiner.query.get(examiner_id)
    if not examiner:
        return jsonify({'message': 'examiner not found'}), 404
    if examiner.status != 'active':
        return jsonify({'message': 'examiner is not active'}), 400
    if examiner_id == slot.examiner_id:
        return jsonify({'message': 'this examiner already owns the slot'}), 409

    if not any(link.exam_id == slot.exam_id for link in examiner.assigned_exams):
        return jsonify({'message': 'examiner is not assigned to this exam'}), 400

    for other in ExamSlot.query.filter(ExamSlot.examiner_id == examiner_id, ExamSlot.status != 'cancelled').all():
        if other.slot_start_time < slot.slot_end_time and other.slot_end_time > slot.slot_start_time:
            return jsonify({'message': f'new examiner has an overlapping slot {other.slot_id}'}), 409

    slot.examiner_id = examiner_id

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'examiner could not be changed'}), 500

    return jsonify({'message': 'slot examiner changed successfully'}), 200

# ---------------------------------------------- ADMIN: BOOKINGS ----------------------------------------------

@app.route('/admin/bookings', methods=['GET'])
@jwt_required()
def admin_get_bookings():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    search = request.args.get('search', '').strip()
    exam_id = request.args.get('exam_id', '').strip()
    status = request.args.get('status', '').strip()
    student_id = request.args.get('student_id', '').strip()

    query = (Booking.query
             .join(Student, Booking.student_id == Student.student_id)
             .join(ExamDetails, Booking.exam_id == ExamDetails.exam_id))

    if search:
        like = f'%{search}%'
        query = query.filter(Student.name.ilike(like) | ExamDetails.exam_name.ilike(like))
    if exam_id:
        query = query.filter(Booking.exam_id == exam_id)
    if status:
        query = query.filter(Booking.status == status)
    if student_id:
        query = query.filter(Booking.student_id == student_id)

    bookings = query.order_by(Booking.booking_date.desc()).all()

    return jsonify({
        'total_bookings': len(bookings),
        'bookings': [{
            'booking_id': b.booking_id,
            'student_id': b.student_id,
            'student_name': b.student.name,
            'exam_id': b.exam_id,
            'exam_name': b.exam.exam_name,
            'slot_id': b.slot_id,
            'slot_start_time': b.slot.slot_start_time.isoformat(),
            'examiner_name': b.slot.examiner.name,
            'status': b.status,
            'booking_date': b.booking_date.isoformat()
        } for b in bookings]
    }), 200


@app.route('/admin/bookings/<int:booking_id>/reschedule', methods=['PUT'])
@jwt_required()
def admin_reschedule_booking(booking_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    booking = Booking.query.get(booking_id)
    if not booking:
        return jsonify({'message': 'booking not found'}), 404
    if booking.status != 'booked':
        return jsonify({'message': f'a {booking.status} booking cannot be rescheduled'}), 409

    data = request.get_json(silent=True) or {}
    try:
        new_slot_id = int(data.get('new_slot_id'))
    except (TypeError, ValueError):
        return jsonify({'message': 'new_slot_id must be an integer'}), 400

    new_slot = ExamSlot.query.get(new_slot_id)
    if not new_slot:
        return jsonify({'message': 'new slot not found'}), 404
    if new_slot.exam_id != booking.exam_id:
        return jsonify({'message': 'new slot belongs to a different exam'}), 400
    if new_slot.slot_id == booking.slot_id:
        return jsonify({'message': 'booking is already in this slot'}), 409
    if new_slot.status != 'available':
        return jsonify({'message': f'new slot is {new_slot.status}'}), 409

    old_slot = booking.slot

    try:
        updated = ExamSlot.query.filter(
            ExamSlot.slot_id == new_slot_id,
            ExamSlot.status == 'available',
            ExamSlot.available_seats > 0
        ).update({ExamSlot.available_seats: ExamSlot.available_seats - 1}, synchronize_session=False)

        if updated == 0:
            db.session.rollback()
            return jsonify({'message': 'new slot is full'}), 409

        ExamSlot.query.filter(ExamSlot.slot_id == old_slot.slot_id).update(
            {ExamSlot.available_seats: ExamSlot.available_seats + 1}, synchronize_session=False)

        booking.slot_id = new_slot_id
        db.session.flush()

        db.session.refresh(new_slot)
        db.session.refresh(old_slot)
        if new_slot.available_seats == 0:
            new_slot.status = 'full'
        if old_slot.status == 'full' and old_slot.available_seats > 0:
            old_slot.status = 'available'

        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'booking could not be rescheduled'}), 500

    return jsonify({'message': 'booking rescheduled successfully', 'new_slot_id': new_slot_id}), 200


# ---------------------------------------------- ADMIN: PUBLISH RESULTS ----------------------------------------------

@app.route('/admin/exams/<int:exam_id>/publish-results', methods=['POST'])
@jwt_required()
def admin_publish_results(exam_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    exam = ExamDetails.query.get(exam_id)
    if not exam:
        return jsonify({'message': 'exam not found'}), 404
    if exam.status != 'Completed':
        return jsonify({'message': 'results can be published only when exam status is Completed'}), 409

    evaluations = (Evaluation.query
                   .join(Booking, Evaluation.booking_id == Booking.booking_id)
                   .filter(Booking.exam_id == exam_id, Evaluation.status == 'completed')
                   .all())

    if not evaluations:
        return jsonify({'message': 'nothing to publish', 'published_count': 0}), 200

    for ev in evaluations:
        ev.status = 'published'

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'results could not be published'}), 500

    return jsonify({'message': 'results published successfully', 'published_count': len(evaluations)}), 200

# ---------------------------------------------- ADMIN: EXAM CENTERS ----------------------------------------------

def center_json(c):
    return {
        'center_id': c.center_id,
        'center_name': c.center_name,
        'address': c.address,
        'capacity': c.capacity,
        'status': c.status,
        'total_slots': len(c.slots)
    }


def parse_capacity(value):
    try:
        capacity = int(value)
    except (TypeError, ValueError):
        return None
    return capacity if capacity > 0 else None


@app.route('/admin/centers', methods=['GET'])
@jwt_required()
def admin_get_centers():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    query = ExamCenter.query
    if search:
        like = f'%{search}%'
        query = query.filter(ExamCenter.center_name.ilike(like) | ExamCenter.address.ilike(like))
    if status:
        query = query.filter_by(status=status)

    centers = query.order_by(ExamCenter.center_name).all()
    return jsonify({'total_centers': len(centers), 'centers': [center_json(c) for c in centers]}), 200


@app.route('/admin/centers', methods=['POST'])
@jwt_required()
def admin_create_center():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    data = request.get_json(silent=True) or {}
    center_name = (data.get('center_name') or '').strip()
    address = (data.get('address') or '').strip()
    capacity = parse_capacity(data.get('capacity'))

    if not center_name or not address:
        return jsonify({'message': 'center_name and address are required'}), 400
    if len(center_name) > 100 or len(address) > 255:
        return jsonify({'message': 'center_name max 100 and address max 255 characters'}), 400
    if capacity is None:
        return jsonify({'message': 'capacity must be a positive number'}), 400
    if ExamCenter.query.filter(db.func.lower(ExamCenter.center_name) == center_name.lower()).first():
        return jsonify({'message': 'center with this name already exists'}), 409

    center = ExamCenter(center_name=center_name, address=address, capacity=capacity)
    try:
        db.session.add(center)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not create center'}), 500

    return jsonify({'message': 'center created', 'center': center_json(center)}), 201


@app.route('/admin/centers/<int:center_id>', methods=['PUT'])
@jwt_required()
def admin_update_center(center_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    center = ExamCenter.query.get(center_id)
    if not center:
        return jsonify({'message': 'center not found'}), 404

    data = request.get_json(silent=True) or {}
    center_name = (data.get('center_name', center.center_name) or '').strip()
    address = (data.get('address', center.address) or '').strip()
    capacity = parse_capacity(data.get('capacity', center.capacity))
    status = data.get('status', center.status)

    if not center_name or not address:
        return jsonify({'message': 'center_name and address cannot be empty'}), 400
    if len(center_name) > 100 or len(address) > 255:
        return jsonify({'message': 'center_name max 100 and address max 255 characters'}), 400
    if capacity is None:
        return jsonify({'message': 'capacity must be a positive number'}), 400
    if status not in ('active', 'inactive'):
        return jsonify({'message': 'status must be active or inactive'}), 400

    duplicate = ExamCenter.query.filter(db.func.lower(ExamCenter.center_name) == center_name.lower(),
                                        ExamCenter.center_id != center_id).first()
    if duplicate:
        return jsonify({'message': 'center with this name already exists'}), 409

    biggest = max((s.maximum_students for s in center.slots), default=0)
    if capacity < biggest:
        return jsonify({'message': f'capacity cannot be less than {biggest}, an existing slot already uses it'}), 409

    center.center_name, center.address, center.capacity, center.status = center_name, address, capacity, status
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not update center'}), 500

    return jsonify({'message': 'center updated', 'center': center_json(center)}), 200


@app.route('/admin/centers/<int:center_id>', methods=['DELETE'])
@jwt_required()
def admin_delete_center(center_id):
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin access'}), 403

    center = ExamCenter.query.get(center_id)
    if not center:
        return jsonify({'message': 'center not found'}), 404

    try:
        if center.slots:
            center.status = 'inactive'
            db.session.commit()
            return jsonify({'message': 'center has slots, so it was set to inactive instead of deleted'}), 200
        db.session.delete(center)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'could not delete center'}), 500

    return jsonify({'message': 'center deleted successfully'}), 200


@app.route('/examiner/centers', methods=['GET'])
@jwt_required()
def examiner_get_centers():
    examiner, error = current_examiner()
    if error:
        return error
    centers = ExamCenter.query.filter_by(status='active').order_by(ExamCenter.center_name).all()
    return jsonify({'centers': [{'center_id': c.center_id, 'center_name': c.center_name,
                                 'capacity': c.capacity} for c in centers]}), 200

# ---------------------------------------------- ADMIN: REPORTS ----------------------------------------------
@app.route('/admin/reports', methods=['GET'])
@jwt_required()
@cached_view(60)
def admin_reports():
    _, role = current_identity()
    if role != 'admin':
        return jsonify({'message': 'only admin can access'}), 403

    booking_status = dict(db.session.query(Booking.status, db.func.count(Booking.booking_id))
                          .group_by(Booking.status).all())
    exam_status = dict(db.session.query(ExamDetails.status, db.func.count(ExamDetails.exam_id))
                       .group_by(ExamDetails.status).all())

    exam_rows = []
    for exam in ExamDetails.query.order_by(ExamDetails.exam_name).all():
        bookings = Booking.query.filter(Booking.exam_id == exam.exam_id, Booking.status != 'cancelled').count()
        scores = [ev.total_marks for ev in Evaluation.query
                  .join(Booking, Evaluation.booking_id == Booking.booking_id)
                  .filter(Booking.exam_id == exam.exam_id, Evaluation.status.in_(['completed', 'published'])).all()]
        average = round(sum(scores) / len(scores) / exam.max_marks * 100, 1) if scores and exam.max_marks else None
        exam_rows.append({
            'exam_name': exam.exam_name,
            'bookings': bookings,
            'evaluated': len(scores),
            'average_percentage': average
        })

    today = datetime.now()
    months = []
    year, month = today.year, today.month
    for _ in range(6):
        months.append((year, month))
        month -= 1
        if month == 0:
            year, month = year - 1, 12
    months.reverse()
    monthly = {key: 0 for key in months}
    for (booking_date,) in db.session.query(Booking.booking_date).all():
        key = (booking_date.year, booking_date.month)
        if key in monthly:
            monthly[key] += 1

    course_rows = (db.session.query(Course.course_name, db.func.count(Student.student_id))
                   .outerjoin(Student, Student.course_id == Course.course_id)
                   .group_by(Course.course_id).order_by(Course.course_name).all())

    return jsonify({
        'booking_status': booking_status,
        'exam_status': exam_status,
        'exams': exam_rows,
        'monthly_bookings': {
            'labels': [datetime(y, m, 1).strftime('%b %Y') for y, m in months],
            'values': [monthly[key] for key in months]
        },
        'students_by_course': {
            'labels': [name for name, _ in course_rows],
            'values': [count for _, count in course_rows]
        }
    }), 200



if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)

