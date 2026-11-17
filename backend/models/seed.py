from datetime import datetime, timedelta

from models.model import (
    db, User, Examiner, Student, Course, ExamCenter, ExamDetails,
    ExamRubric, ExamSlot, Booking, Evaluation, EvaluationDetail, ExamExaminer,
)

TODAY = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)


def at(days, hour=0, minute=0):
    """Date/time: `days` from today (negative = past) at hour:minute."""
    return TODAY + timedelta(days=days, hours=hour, minutes=minute)


def seed_data():
    if User.query.first():
        print('Data pehle se hai, seed skip kiya.')
        return

    # =====================================================================
    # 1. COURSES  (4 active + 1 inactive)
    # =====================================================================
    bca = Course(course_id='CRS001', course_name='Bachelor of Computer Applications', course_code='BCA',
                 course_department='Computer Science', description='3 year undergraduate programme in computer applications')
    bba = Course(course_id='CRS002', course_name='Bachelor of Business Administration', course_code='BBA',
                 course_department='Management', description='3 year undergraduate programme in business studies')
    mca = Course(course_id='CRS003', course_name='Master of Computer Applications', course_code='MCA',
                 course_department='Computer Science', description='2 year postgraduate programme in computer applications')
    mba = Course(course_id='CRS004', course_name='Master of Business Administration', course_code='MBA',
                 course_department='Management', description='2 year postgraduate programme in management')
    diploma = Course(course_id='CRS005', course_name='Diploma in Web Design', course_code='DWD',
                     course_department='Computer Science', description='Old diploma course, no new admissions',
                     status='inactive')                      # inactive course: admin can show activate / deactivate
    courses = [bca, bba, mca, mba, diploma]

    # =====================================================================
    # 2. ADMIN + EXAMINERS  (1 admin, 4 active examiners, 1 inactive examiner)
    # =====================================================================
    admin = User(username='admin', email_id='admin@example.com', role='admin', password='admin123')

    def make_examiner(username, name, department, phone, status='active'):
        user = User(username=username, email_id=username + '@example.com', role='examiner', password='exam123')
        return Examiner(user=user, name=name, department=department, contact_number=phone, status=status)

    sharma = make_examiner('prof_sharma', 'Dr. Anil Sharma', 'Computer Science', '9811100001')
    verma = make_examiner('prof_verma', 'Dr. Sunita Verma', 'Computer Science', '9811100002')
    gupta = make_examiner('prof_gupta', 'Dr. Rajesh Gupta', 'Management', '9811100003')
    iyer = make_examiner('prof_iyer', 'Dr. Meena Iyer', 'Management', '9811100004')
    khan = make_examiner('prof_khan', 'Dr. Imran Khan', 'Computer Science', '9811100005', status='inactive')
    examiners = [sharma, verma, gupta, iyer, khan]

    # =====================================================================
    # 3. STUDENTS  (18 active + 1 inactive; all passwords: student123)
    # =====================================================================
    student_rows = [
        # username,   name,               course, phone,        status
        ('student01', 'Aarav Singh',      bca, '9822200001', 'active'),
        ('student02', 'Riya Sharma',      bca, '9822200002', 'active'),
        ('student03', 'Karan Mehta',      bca, '9822200003', 'active'),
        ('student04', 'Neha Joshi',       bca, '9822200004', 'active'),
        ('student05', 'Rohan Verma',      bca, '9822200005', 'active'),
        ('student06', 'Simran Kaur',      bca, '9822200006', 'active'),
        ('student07', 'Priya Nair',       bba, '9822200007', 'active'),
        ('student08', 'Aditya Rao',       bba, '9822200008', 'active'),
        ('student09', 'Sneha Patil',      bba, '9822200009', 'active'),
        ('student10', 'Manish Kulkarni',  bba, '9822200010', 'active'),
        ('student11', 'Vikram Chauhan',   mca, '9822200011', 'active'),
        ('student12', 'Anjali Mishra',    mca, '9822200012', 'active'),
        ('student13', 'Harsh Vardhan',    mca, '9822200013', 'active'),
        ('student14', 'Pooja Bansal',     mca, '9822200014', 'active'),
        ('student15', 'Nikhil Arora',     mba, '9822200015', 'active'),
        ('student16', 'Divya Menon',      mba, '9822200016', 'active'),
        ('student17', 'Saurabh Tiwari',   mba, '9822200017', 'active'),
        ('student18', 'Tanvi Desai',      mba, '9822200018', 'active'),
        ('student19', 'Ravi Pandey',      bba, '9822200019', 'inactive'),   # inactive student: cannot log in
    ]
    students = {}
    for username, name, course, phone, status in student_rows:
        user = User(username=username, email_id=username + '@example.com', role='student', password='student123')
        students[username] = Student(user=user, course=course, name=name, contact_number=phone, status=status)

    # =====================================================================
    # 4. EXAM CENTERS  (3 active + 1 inactive)
    # =====================================================================
    main_hall = ExamCenter(center_name='Main Campus Exam Hall', address='Main Campus, Jaipur', capacity=60)
    annex_lab = ExamCenter(center_name='City Annex Lab', address='City Annex, Civil Lines, Jaipur', capacity=30)
    seminar = ExamCenter(center_name='Seminar Room 2', address='Admin Block, 2nd Floor, Jaipur', capacity=20)
    old_lab = ExamCenter(center_name='Old Block Lab', address='Old Block, Jaipur', capacity=25, status='inactive')
    centers = [main_hall, annex_lab, seminar, old_lab]

    # =====================================================================
    # 5. EXAMS  - one exam for EVERY status of the life cycle
    #    Draft -> Slot Creation -> Booking Open -> Closed -> Completed
    # =====================================================================
    def make_exam(course, name, etype, mode, status, duration, weighted,
                  create_from, create_to, book_from, book_to, max_marks=100):
        return ExamDetails(course=course, exam_name=name, exam_type=etype, exam_mode=mode, status=status,
                           duration=duration, max_marks=max_marks, weighted_marks=weighted,
                           slot_created_start=at(create_from), slot_created_end=at(create_to),
                           slot_booking_start=at(book_from), slot_booking_end=at(book_to))

    # Draft: no rubrics, no examiner yet -> admin can add them live
    e_draft = make_exam(bca, 'Database Systems Viva', 'Viva', 'offline', 'Draft', 20, 30.0, 20, 30, 31, 45)
    # Slot Creation: rubrics ready, examiners assigned, examiner can create slots
    e_slotc = make_exam(mca, 'Cloud Computing Project Demo', 'Project Demo', 'offline', 'Slot Creation', 30, 40.0,
                        -3, 10, 11, 25)
    # Booking Open (offline): students can book / cancel
    e_open1 = make_exam(bba, 'Marketing Project Demo', 'Project Demo', 'offline', 'Booking Open', 30, 40.0,
                        -20, -8, -5, 10)
    # Booking Open (online): meeting link, no center
    e_open2 = make_exam(mca, 'Machine Learning Viva', 'Viva', 'online', 'Booking Open', 25, 30.0,
                        -20, -8, -4, 9)
    # Closed: bookings over, examiners must grade (some pending, some done)
    e_closed = make_exam(bca, 'Web Technologies Viva', 'Viva', 'offline', 'Closed', 20, 30.0,
                         -40, -30, -28, -5)
    # Completed, results NOT published yet: admin can publish live
    e_done = make_exam(mba, 'Operations Research Viva', 'Viva', 'offline', 'Completed', 25, 30.0,
                       -70, -60, -58, -40)
    # Completed and published: students see results, CSV export has marks
    e_pub = make_exam(bca, 'Python Programming Viva', 'Viva', 'offline', 'Completed', 20, 30.0,
                      -100, -90, -88, -70)
    exams = [e_draft, e_slotc, e_open1, e_open2, e_closed, e_done, e_pub]

    # =====================================================================
    # 6. RUBRICS  (every exam except the Draft one; marks add up to 100, weightage to 100)
    # =====================================================================
    def make_rubrics(exam, items):
        return [ExamRubric(exam=exam, criterion_name=n, maximum_marks=m, weightage=float(m), description=d)
                for n, m, d in items]

    r_slotc = make_rubrics(e_slotc, [
        ('Architecture Design', 40, 'Quality of the cloud architecture and service choices'),
        ('Working Demo', 40, 'Live demo of the deployed project'),
        ('Documentation', 20, 'Clarity of report and diagrams')])
    r_open1 = make_rubrics(e_open1, [
        ('Idea and Research', 40, 'Originality and market research'),
        ('Presentation', 30, 'Structure and delivery of the presentation'),
        ('Q&A Handling', 30, 'Answers to the examiner questions')])
    r_open2 = make_rubrics(e_open2, [
        ('Algorithm Understanding', 40, 'Theory behind the chosen algorithms'),
        ('Implementation', 40, 'Correctness of the code and results'),
        ('Communication', 20, 'Clarity of explanation')])
    r_closed = make_rubrics(e_closed, [
        ('HTML and CSS Concepts', 30, 'Semantics, layout and responsive design'),
        ('JavaScript and Frameworks', 40, 'JS fundamentals and use of a framework'),
        ('Practical Demo', 20, 'Working demonstration of the student project'),
        ('Communication', 10, 'Clarity of explanation')])
    r_done = make_rubrics(e_done, [
        ('Problem Formulation', 30, 'Building the model from the problem statement'),
        ('Solution Method', 40, 'Correct use of the optimisation method'),
        ('Interpretation', 30, 'Meaning of the result for the business')])
    r_pub = make_rubrics(e_pub, [
        ('Concept Clarity', 40, 'Understanding of core Python concepts'),
        ('Practical Knowledge', 40, 'Coding and problem solving'),
        ('Communication', 20, 'Clarity of explanation')])
    rubrics = r_slotc + r_open1 + r_open2 + r_closed + r_done + r_pub

    # =====================================================================
    # 7. EXAM - EXAMINER ASSIGNMENTS  (many-to-many)
    # =====================================================================
    assignment_rows = [
        (e_slotc, sharma), (e_slotc, verma),
        (e_open1, gupta), (e_open1, iyer),
        (e_open2, sharma),
        (e_closed, sharma), (e_closed, verma),
        (e_done, iyer), (e_done, gupta),
        (e_pub, sharma), (e_pub, verma),
    ]
    assignments = [ExamExaminer(exam=e, examiner=x) for e, x in assignment_rows]

    # =====================================================================
    # 8. SLOTS  (seat counts are calculated automatically below from the bookings)
    # =====================================================================
    def make_slot(exam, examiner, center, start, end, max_students, status='available', link=None):
        return ExamSlot(exam=exam, examiner=examiner, center=center, slot_start_time=start, slot_end_time=end,
                        maximum_students=max_students, available_seats=max_students,
                        status=status, Meeting_link=link)

    # Slot Creation exam: two slots already created, no bookings yet
    s_c1 = make_slot(e_slotc, sharma, main_hall, at(30, 10), at(30, 12), 4)
    s_c2 = make_slot(e_slotc, verma, annex_lab, at(30, 14), at(30, 16), 4)
    # Booking Open (offline): one normal slot, one slot of size 1 that becomes FULL
    s_o1 = make_slot(e_open1, gupta, annex_lab, at(12, 10), at(12, 13), 3)
    s_o2 = make_slot(e_open1, iyer, seminar, at(12, 14), at(12, 17), 1)
    # Booking Open (online): meeting link, no center
    s_o3 = make_slot(e_open2, sharma, None, at(11, 15), at(11, 17), 5, link='https://meet.example.com/ml-viva')
    # Closed exam (slots were held 2 days ago, grading pending)
    s_k1 = make_slot(e_closed, sharma, main_hall, at(-2, 10), at(-2, 12), 3)
    s_k2 = make_slot(e_closed, verma, main_hall, at(-2, 14), at(-2, 16), 4)
    # Completed, not published
    s_d1 = make_slot(e_done, iyer, seminar, at(-35, 10), at(-35, 12), 2, status='completed')
    s_d2 = make_slot(e_done, gupta, annex_lab, at(-35, 14), at(-35, 16), 2, status='completed')
    # Completed and published
    s_p1 = make_slot(e_pub, sharma, main_hall, at(-60, 10), at(-60, 12), 3, status='completed')
    s_p2 = make_slot(e_pub, verma, main_hall, at(-60, 14), at(-60, 16), 3, status='completed')
    slots = [s_c1, s_c2, s_o1, s_o2, s_o3, s_k1, s_k2, s_d1, s_d2, s_p1, s_p2]

    # =====================================================================
    # 9. BOOKINGS  (booked / completed / cancelled)
    # =====================================================================
    booking_rows = [
        # (student,     slot,  booked on,     status)
        # --- Booking Open, offline: student09 has NO booking -> can book it live; student08 cancelled
        ('student07', s_o1, at(-4, 11), 'booked'),
        ('student08', s_o1, at(-4, 12), 'cancelled'),
        ('student10', s_o2, at(-3, 9), 'booked'),            # slot s_o2 is now full
        # --- Booking Open, online: student13 and student14 have NO booking
        ('student11', s_o3, at(-3, 10), 'booked'),
        ('student12', s_o3, at(-2, 16), 'booked'),
        # --- Closed: grading in progress
        ('student01', s_k1, at(-20, 10), 'completed'),       # already evaluated
        ('student02', s_k1, at(-20, 11), 'booked'),          # pending evaluation
        ('student03', s_k2, at(-19, 10), 'completed'),       # already evaluated
        ('student04', s_k2, at(-19, 11), 'booked'),          # pending evaluation
        ('student05', s_k2, at(-18, 12), 'booked'),          # pending evaluation
        ('student06', s_k2, at(-18, 13), 'cancelled'),
        # --- Completed, results not published
        ('student15', s_d1, at(-50, 10), 'completed'),
        ('student16', s_d1, at(-50, 11), 'completed'),
        ('student17', s_d2, at(-49, 10), 'completed'),
        ('student18', s_d2, at(-49, 11), 'completed'),
        # --- Completed and published (all 6 BCA students)
        ('student01', s_p1, at(-80, 10), 'completed'),
        ('student02', s_p1, at(-80, 11), 'completed'),
        ('student03', s_p1, at(-79, 10), 'completed'),
        ('student04', s_p2, at(-79, 11), 'completed'),
        ('student05', s_p2, at(-78, 10), 'completed'),
        ('student06', s_p2, at(-78, 11), 'completed'),
    ]
    bookings = {}                                   # (username, exam name) -> Booking
    for username, slot, booked_on, status in booking_rows:
        b = Booking(student=students[username], slot=slot, exam=slot.exam, booking_date=booked_on, status=status)
        bookings[(username, slot.exam.exam_name)] = b

    # seats and slot status follow the bookings (cancelled bookings free the seat)
    for slot in slots:
        active = [b for b in bookings.values() if b.slot is slot and b.status in ('booked', 'completed')]
        slot.available_seats = slot.maximum_students - len(active)
        if slot.status != 'completed':
            slot.status = 'full' if slot.available_seats == 0 else 'available'

    # =====================================================================
    # 10. EVALUATIONS + per-rubric marks
    #     status 'completed' = graded by examiner, not visible to student yet
    #     status 'published' = visible to student
    # =====================================================================
    evaluation_rows = [
        # (student,     exam,    marks per rubric (in rubric order),  remarks,                        status,      date)
        # Closed exam: only 2 of 5 evaluated, rest pending
        ('student01', e_closed, r_closed, (26, 33, 17, 9), 'Strong frontend skills and a clean demo.', 'completed', at(-2, 13)),
        ('student03', e_closed, r_closed, (22, 30, 15, 8), 'Good basics, should practise frameworks.', 'completed', at(-2, 17)),
        # Completed, not published
        ('student15', e_done, r_done, (26, 34, 25), 'Excellent model and clear interpretation.', 'completed', at(-35, 12)),
        ('student16', e_done, r_done, (22, 30, 21), 'Good attempt, explain results in more detail.', 'completed', at(-35, 13)),
        ('student17', e_done, r_done, (18, 28, 20), 'Method is right, formulation had small errors.', 'completed', at(-35, 16)),
        ('student18', e_done, r_done, (24, 36, 26), 'Very confident presentation.', 'completed', at(-35, 17)),
        # Completed and published
        ('student01', e_pub, r_pub, (35, 34, 17), 'Very good understanding of Python.', 'published', at(-60, 12)),
        ('student02', e_pub, r_pub, (30, 28, 15), 'Good attempt, improve problem solving speed.', 'published', at(-60, 12)),
        ('student03', e_pub, r_pub, (38, 36, 18), 'Outstanding performance.', 'published', at(-60, 13)),
        ('student04', e_pub, r_pub, (25, 27, 12), 'Needs more practice with data structures.', 'published', at(-60, 16)),
        ('student05', e_pub, r_pub, (33, 30, 16), 'Solid performance overall.', 'published', at(-60, 16)),
        ('student06', e_pub, r_pub, (29, 31, 14), 'Good effort, work on communication.', 'published', at(-60, 17)),
    ]
    evaluations = []
    for username, exam, rubric_list, marks, remarks, status, when in evaluation_rows:
        booking = bookings[(username, exam.exam_name)]
        assert len(marks) == len(rubric_list), 'one mark per rubric'
        for m, r in zip(marks, rubric_list):
            assert 0 <= m <= r.maximum_marks, f'{username}: {m} is above max of {r.criterion_name}'
        evaluation = Evaluation(booking=booking, student=booking.student, examiner=booking.slot.examiner,
                                total_marks=float(sum(marks)), remarks=remarks, evaluation_date=when, status=status)
        evaluations.append(evaluation)
        for m, r in zip(marks, rubric_list):
            evaluations.append(EvaluationDetail(evaluation=evaluation, rubric=r, marks_obtained=float(m),
                                                remarks=None))

    # =====================================================================
    # SAVE EVERYTHING IN ONE TRANSACTION
    # =====================================================================
    try:
        db.session.add(admin)
        db.session.add_all(courses)
        db.session.add_all(examiners)
        db.session.add_all(students.values())
        db.session.add_all(centers)
        db.session.add_all(exams)
        db.session.add_all(rubrics)
        db.session.add_all(assignments)
        db.session.add_all(slots)
        db.session.add_all(bookings.values())
        db.session.add_all(evaluations)
        db.session.commit()
    except Exception:
        db.session.rollback()          # on error nothing is half-saved
        raise

    print('Seed data insert ho gaya.')
    print('-' * 62)
    print('DEMO LOGINS')
    print('  Admin    : admin@example.com          / admin123')
    print('  Examiner : prof_sharma@example.com    / exam123   (also prof_verma, prof_gupta, prof_iyer)')
    print('  Student  : student01@example.com      / student123 (student01 ... student18)')
    print('  Inactive : student19, prof_khan (cannot log in; admin can activate)')
    print('-' * 62)
    print('WHAT TO DEMO WITH WHOM')
    print('  Admin      : Draft exam (add rubrics), Completed exam "Operations Research Viva" -> Publish Results')
    print('  prof_sharma: "Cloud Computing" slots (Slot Creation); grade student02 in "Web Technologies Viva"')
    print('  prof_verma : grade student04 / student05 in "Web Technologies Viva"')
    print('  student09  : book a slot in "Marketing Project Demo" (slot 2 is full, slot 1 has seats)')
    print('  student13  : book a slot in the online "Machine Learning Viva"')
    print('  student01  : history, published result and CSV export (has bookings)')