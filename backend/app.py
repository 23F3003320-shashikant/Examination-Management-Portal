from datetime import datetime
 
from models.model import (
    db, User, Examiner, Student, Course, ExamCenter, ExamDetails,
    ExamRubric, ExamSlot, Booking, Evaluation, EvaluationDetail,
)
 
from models.seed import seed_data

from flask import Flask, jsonify, request

from flask_jwt_extended import JWTManager, create_access_token, get_jwt_identity,jwt_required, get_jwt



app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config["JWT_SECRET_KEY"]="JWT-SECRET-KEY"

db.init_app(app)
jwt = JWTManager(app)

def make_token(user):
    role = user.role.lower()
    return create_access_token(
        identity=user.email_id,
        additional_claims={"role":role}
    )

def current_identity():
    email_id = get_jwt_identity()
    role = get_jwt().get("role")
    return email_id, role

# ----------------------------------------------AUTH-------------------------------------------------------------
@app.route('/',methods=["GET" ])
def home():
    return jsonify("home page"), 200


@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    name=data.get('name')
    username=data.get('username')
    email_id=data.get('email_id')
    password=data.get('password')
    course_id=data.get('course_id')
    contact_number=data.get('contact_number')
    if not all([name, username, email_id, password, course_id, contact_number]):
        return jsonify({'message':'require field are not filled'}), 400

    if '@' not in email_id:
        return jsonify({'message':' invalid email'})

    if User.query.filter_by(email_id=email_id).first():
        return jsonify({'message':'email_id already registered'}), 409

    if User.query.filter_by(username=username).first():
        return jsonify({'message':'Username already taken'}), 409

    course = Course.query.get(course_id)
    if not course:
        return jsonify({'message':'course not found'}), 404
    if course.status != 'active':
        return jsonify({'message':'Course is not active'}), 400

    try:
        user=User(username=username, email_id=email_id, password=password, role="student")
        student=Student(user_id= user.user_id, name=name, course_id=course_id, contact_number=contact_number)
        db.session.add(user)
        db.session.flush()

        student=Student(user_id= user.user_id, name=name, course_id=course_id, contact_number=contact_number)
        db.session.add(student)
        db.session.commit()

        return jsonify({'message':"registration successfull", 
                            'student_id':student.student_id,
                            'user_id':user.user_id}), 201
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'Registration failed'}), 500


@app.route('/login', methods=["POST"])
def login():
    data = request.get_json()
    email_id= data.get("email_id","")
    password= data.get("password")

    user = User.query.filter_by(email_id=email_id).first()


    if not email_id or not password:
        return jsonify({"message":"email id and password required"}), 400
    
    if not user or user.password != password:
        return jsonify({"message": "Invalid email or password"}), 401


    role = (user.role).lower()
    token= make_token(user)
    return jsonify({
        "message":f"{role} login sucessfully",
        "token" : token, "role":role,
        "user_id": user.user_id, "email_id":user.email_id
    }), 200


@app.route('/me', methods=['GET'])
@jwt_required()
def me():
    token_email, _= current_identity()
    user=User.query.filter_by(email_id=token_email).first()

    if user is None:
        return jsonify({'message':'user not found'}), 404
    
    data={'email_id':user.email_id,
        'username':user.username,
        'user_id':user.user_id,
        'role':user.role}

    if user.role=='student':
        student= Student.query.filter_by(user_id=user.user_id).first()
        data.update({ 'name':student.name,
        'contact':student.contact_number,
        'course_id':student.course_id,
        'course_name':student.course.course_name})

    elif user.role == 'examiner':
        examiner=Examiner.query.filter_by(user_id=user.user_id).first()
        data.update({ 'name':examiner.name,
        'department':examiner.department,
        'contact':examiner.contact_number})

    return jsonify(data), 200


@app.route('/profile', methods=['PUT'])
@jwt_required()
def profile():
    email_id, _= current_identity()

    data=request.get_json()
    name=data.get('name')
    contact_number=data.get('contact_number')
    password=data.get('password')

    user=User.query.filter_by(email_id=email_id).first()

    if user is None:
        return jsonify({'message':'update profile not found'}), 404
    
    if user.role == 'student':
        p=user.student

    elif user.role == 'examiner':
        p=user.examiner

    if name:
        p.name=name
    if contact_number:
        p.contact_number=contact_number
    if password:
        user.password=password

    db.session.commit()

    return jsonify({'message':'update successfull'}), 200

# ----------------------------------------------admin route--------------------------------------------------------------------

@app.route('/admin/dashboard', methods=['GET'])
@jwt_required()
def admin_dashborad():

    email_id, role = current_identity()

    if role != 'admin':
        return jsonify({'message':'only admin can access'}), 403


    data={
    'total_courses'  : Course.query.count(),
    'total_exams'    : ExamDetails.query.count(),
    'total_students' : Student.query.count(),
    'total_examiner' : Examiner.query.count(),
    'total_slots'    : ExamSlot.query.count(),
    'total_booking'  : Booking.query.count()}

    return jsonify(data), 200


@app.route('/admin/courses', methods=['GET'])
@jwt_required()
def list_course():
    _, role= current_identity()

    if role != 'admin':
        return jsonify({'message':'admin access only'}), 403

    search = request.args.get('search', '').strip()
    status = request.args.get('status', '').strip()
    query =Course.query

    if search:
        like =f"%{search}"
        query = query.filter(
            Course.course_name.ilike(like) |
            Course.course_code.ilike(like) |
            Course.course_department.ilike(like) )
    if status:
        query = query.filter_by(status=status)
    
    courses = query.all()
    return jsonify([{
        'course_id':c.course_id,
        'course_code':c.course_code,
        'course_name':c.course_name,
        'course_department':c.course_department,
        'description': c.description,
        'status': c.status
    } for c in courses]), 200



@app.route('/admin/courses', methods=['POST'])
@jwt_required()
def create_course():
    _, role= current_identity()

    if role != 'admin':
        return jsonify({'message':'admin access only'}), 403
    
    data= request.get_json()

    code=data.get('code')
    name=data.get('name')
    department=data.get('department')
    description=data.get('description')

    if not all([code, name, department]):
        return jsonify({'message':'course_code, course_name and course_department are required'}), 400
    
    course=Course( course_id = f"CRS{Course.query.count() + 1:03d}", course_code=code, course_name=name,
                course_department=department, description=description)
    try:
        db.session.add(course)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({'message': 'Could not create course'}), 500
    return jsonify({'message':'created course', 'course_code':code, 'course_name':name,
                        'course_department':department, 'description':description
                        }), 200



@app.route('/admin/courses/<course_id>', methods=['GET'])
@jwt_required()
def get_course(course_id):
    _, role = current_identity()

    if role!='admin' :
        return jsonify({'message': 'only admin access'}), 403

    course=Course.query.filter_by(course_id=course_id).first()

    if not course:
        return jsonify({'message':'course not found'}), 404
    
    data={'course_id':course.course_id,
            'course_code':course.course_code,
            'course_name':course.course_name,
            'course_department':course.course_department,
            'description': course.description,
            'status': course.status,
            'total_students':len(course.students),
            'total_exams':len(course.exams)}
    
    return jsonify(data), 200
















@app.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    email_id, role= current_identity()
    user= User.query.filter_by(email_id=email_id).first()
    user_id=user.user_id
    username=user.username
    if role == "admin":
       return jsonify({'message':'welcome to admin dashbord',
                       'user_id':user_id,'user_name':username}), 200
    elif role == 'student':
        return jsonify({'message':'welcome to student dashboard',
                        'user_id':user_id,'user_name':username}), 200
    else :
        return jsonify({'message':'welcome to examiner dashboard',
                        'user_id':user_id,'user_name':username}), 200






if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_data()
    app.run(debug=True)
