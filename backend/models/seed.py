from datetime import datetime

from models.model import (
    db, User, Examiner, Student, Course, ExamCenter, ExamDetails,
    ExamRubric, ExamSlot, Booking, Evaluation, EvaluationDetail, ExamExaminer,
)


def seed_data():
    if User.query.first():
        print('Data pehle se hai, seed skip kiya.')
        return

    # ---------- 1. Courses (3) ----------
    bca = Course(course_id='CRS001', course_name='Bachelor of Computer Applications',
                 course_code='BCA', course_department='Computer Science')
    bba = Course(course_id='CRS002', course_name='Bachelor of Business Administration',
                 course_code='BBA', course_department='Management')
    mca = Course(course_id='CRS003', course_name='Master of Computer Applications',
                 course_code='MCA', course_department='Computer Science')

    # ---------- 2. Admin + 3 examiners (user + examiner profile) ----------
    admin = User(username='admin', email_id='admin@example.com', role='admin', password='admin123')

    user_sharma = User(username='prof_sharma', email_id='prof_sharma@example.com', role='examiner', password='exam123')
    user_verma = User(username='prof_verma', email_id='prof_verma@example.com', role='examiner', password='exam123')
    user_gupta = User(username='prof_gupta', email_id='prof_gupta@example.com', role='examiner', password='exam123')

    sharma = Examiner(user=user_sharma, name='Dr. Anil Sharma', department='Computer Science')
    verma = Examiner(user=user_verma, name='Dr. Sunita Verma', department='Computer Science')
    gupta = Examiner(user=user_gupta, name='Dr. Rajesh Gupta', department='Management')

    # ---------- 3. 10 students (har ka user + student profile) ----------
    student_list = [
        # username,    naam,             course
        ('student01', 'Aarav Singh',     bca),
        ('student02', 'Riya Sharma',     bca),
        ('student03', 'Karan Mehta',     bca),
        ('student04', 'Neha Joshi',      bca),
        ('student05', 'Rohan Verma',     bca),
        ('student06', 'Priya Nair',      bba),
        ('student07', 'Aditya Rao',      bba),
        ('student08', 'Sneha Patil',     bba),
        ('student09', 'Vikram Chauhan',  mca),
        ('student10', 'Anjali Mishra',   mca),
    ]
    students = {}   # username se student dhundne ke liye
    for username, name, course in student_list:
        user = User(username=username, email_id=username + '@example.com', role='student', password='student123')
        students[username] = Student(user=user, course=course, name=name)

    # ---------- 4. Exam centers (2) ----------
    main_hall = ExamCenter(center_name='Main Campus Exam Hall', address='Main Campus, Jaipur', capacity=60)
    annex_lab = ExamCenter(center_name='City Annex Lab', address='City Annex, Jaipur', capacity=30)

    # ---------- 5. Exams (3) ----------
    # exam1 purana (Completed) hai, exam2 aur exam3 abhi Booking Open hain
    exam1 = ExamDetails(course=bca, exam_name='Python Programming Viva', exam_type='Viva',
                        exam_mode='offline', status='Completed', duration=20,
                        max_marks=100, weighted_marks=30.0,
                        slot_created_start=datetime(2026, 8, 1), slot_created_end=datetime(2026, 8, 15),
                        slot_booking_start=datetime(2026, 8, 16), slot_booking_end=datetime(2026, 9, 10))
    exam2 = ExamDetails(course=bba, exam_name='Marketing Project Demo', exam_type='Project Demo',
                        exam_mode='offline', status='Booking Open', duration=30,
                        max_marks=100, weighted_marks=40.0,
                        slot_created_start=datetime(2026, 10, 1), slot_created_end=datetime(2026, 10, 20),
                        slot_booking_start=datetime(2026, 10, 10), slot_booking_end=datetime(2026, 11, 5))
    exam3 = ExamDetails(course=mca, exam_name='Machine Learning Viva', exam_type='Viva',
                        exam_mode='online', status='Booking Open', duration=25,
                        max_marks=100, weighted_marks=30.0,
                        slot_created_start=datetime(2026, 10, 1), slot_created_end=datetime(2026, 10, 20),
                        slot_booking_start=datetime(2026, 10, 10), slot_booking_end=datetime(2026, 11, 8))

    # ---------- 6. Rubrics (har exam ke 3 criteria = 9) ----------
    # (exam, criterion, maximum_marks, weightage)
    rubric_list = [
        (exam1, 'Concept Clarity',         40, 40.0),
        (exam1, 'Practical Knowledge',     40, 40.0),
        (exam1, 'Communication',           20, 20.0),
        (exam2, 'Idea and Research',       40, 40.0),
        (exam2, 'Presentation',            30, 30.0),
        (exam2, 'Q&A Handling',            30, 30.0),
        (exam3, 'Algorithm Understanding', 40, 40.0),
        (exam3, 'Implementation',          40, 40.0),
        (exam3, 'Communication',           20, 20.0),
    ]
    rubrics = []
    for exam, criterion, max_marks, weight in rubric_list:
        # model me column ka naam ab maximum_marks (small m) hai
        rubrics.append(ExamRubric(exam=exam, criterion_name=criterion,
                                  maximum_marks=max_marks, weightage=weight))
    # exam1 ke 3 rubrics alag se chahiye (evaluation me kaam aayenge)
    concept, practical, communication = rubrics[0], rubrics[1], rubrics[2]

    # ---------- 7. Exam-Examiner assignments (4) ----------
    # kaunsa examiner kaunse exam ko handle karega
    assignments = [
        ExamExaminer(exam=exam1, examiner=sharma),
        ExamExaminer(exam=exam1, examiner=verma),
        ExamExaminer(exam=exam2, examiner=gupta),
        ExamExaminer(exam=exam3, examiner=sharma),
    ]

    # ---------- 8. Slots (4) ----------
    # available_seats = maximum_students - jitni bookings (neeche bookings se match hai)
    slot1 = ExamSlot(exam=exam1, examiner=sharma, center=main_hall,
                     slot_start_time=datetime(2026, 9, 21, 10, 0), slot_end_time=datetime(2026, 9, 21, 12, 0),
                     maximum_students=3, available_seats=0, status='completed')   # 3 booking
    slot2 = ExamSlot(exam=exam1, examiner=verma, center=main_hall,
                     slot_start_time=datetime(2026, 9, 21, 14, 0), slot_end_time=datetime(2026, 9, 21, 16, 0),
                     maximum_students=3, available_seats=1, status='completed')   # 2 booking
    slot3 = ExamSlot(exam=exam2, examiner=gupta, center=annex_lab,
                     slot_start_time=datetime(2026, 11, 10, 10, 0), slot_end_time=datetime(2026, 11, 10, 13, 0),
                     maximum_students=5, available_seats=2, status='available')   # 3 booking
    slot4 = ExamSlot(exam=exam3, examiner=sharma,        # center nahi diya = online slot
                     slot_start_time=datetime(2026, 11, 12, 15, 0), slot_end_time=datetime(2026, 11, 12, 17, 0),
                     maximum_students=5, available_seats=3, status='available',   # 2 booking
                     Meeting_link='https://meet.example.com/ml-viva')

    # ---------- 9. Bookings (10) ----------
    # (student, slot, booking_date, status)
    booking_list = [
        ('student01', slot1, datetime(2026, 8, 20), 'completed'),
        ('student02', slot1, datetime(2026, 8, 20), 'completed'),
        ('student03', slot1, datetime(2026, 8, 21), 'completed'),
        ('student04', slot2, datetime(2026, 8, 21), 'completed'),
        ('student05', slot2, datetime(2026, 8, 22), 'completed'),
        ('student06', slot3, datetime(2026, 10, 12), 'booked'),
        ('student07', slot3, datetime(2026, 10, 12), 'booked'),
        ('student08', slot3, datetime(2026, 10, 13), 'booked'),
        ('student09', slot4, datetime(2026, 10, 13), 'booked'),
        ('student10', slot4, datetime(2026, 10, 14), 'booked'),
    ]
    bookings = {}
    for username, slot, booking_date, status in booking_list:
        # exam bhi slot se hi liya (slot.exam) taaki dono match rahein
        bookings[username] = Booking(student=students[username], slot=slot, exam=slot.exam,
                                     booking_date=booking_date, status=status)

    # ---------- 10. Evaluations + marks (sirf completed exam1 ke 5 students) ----------
    marks = {
        # student:     (Concept, Practical, Communication)
        'student01': (35, 34, 17),
        'student02': (30, 28, 15),
        'student03': (38, 36, 18),
        'student04': (25, 27, 12),
        'student05': (33, 30, 16),
    }
    evaluations = []
    for username, (m1, m2, m3) in marks.items():
        booking = bookings[username]
        evaluation = Evaluation(booking=booking, student=students[username],
                                examiner=booking.slot.examiner,
                                total_marks=float(m1 + m2 + m3), remarks='Good attempt',
                                evaluation_date=datetime(2026, 9, 22), status='completed')
        evaluations.append(evaluation)
        # har rubric ke marks alag row me
        evaluations.append(EvaluationDetail(evaluation=evaluation, rubric=concept, marks_obtained=float(m1)))
        evaluations.append(EvaluationDetail(evaluation=evaluation, rubric=practical, marks_obtained=float(m2)))
        evaluations.append(EvaluationDetail(evaluation=evaluation, rubric=communication, marks_obtained=float(m3)))

    # ---------- Sab ek saath save ----------
    try:
        db.session.add(admin)
        db.session.add_all([sharma, verma, gupta])
        db.session.add_all(students.values())
        db.session.add_all([bca, bba, mca, main_hall, annex_lab])
        db.session.add_all([exam1, exam2, exam3])
        db.session.add_all(rubrics)
        db.session.add_all(assignments)
        db.session.add_all([slot1, slot2, slot3, slot4])
        db.session.add_all(bookings.values())
        db.session.add_all(evaluations)
        db.session.commit()
        print('Seed data insert ho gaya.')
    except Exception:
        db.session.rollback()   # error aaye to aadha data save nahi hoga
        raise