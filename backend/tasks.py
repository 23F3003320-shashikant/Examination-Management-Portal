import csv
import io
import os
import smtplib
from datetime import date, datetime, time, timedelta
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from collections import Counter

from flask import render_template

from celery_worker import celery_app
from models.model import db, User, Student, Booking, ExamSlot, ExamDetails, Evaluation

SERVER_SMTP_HOST = os.environ.get('MAIL_HOST', 'localhost')
SERVER_SMTP_PORT = int(os.environ.get('MAIL_PORT', 1025))
SENDER_ADDRESS = os.environ.get('MAIL_SENDER', 'exam-portal@example.com')
SMTP_USERNAME = os.environ.get('MAIL_USERNAME', '')
SMTP_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
SMTP_USE_TLS = os.environ.get('MAIL_USE_TLS', '0') == '1'


def send_email(to_address, subject, message, content='text', attachment=None):
    """attachment = (filename, bytes) ya None"""
    msg = MIMEMultipart()
    msg['To'] = to_address
    msg['From'] = SENDER_ADDRESS
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'html' if content == 'html' else 'plain', 'utf-8'))

    if attachment:
        filename, data = attachment
        part = MIMEApplication(data, _subtype='csv', Name=filename)
        part.add_header('Content-Disposition', 'attachment', filename=filename)
        msg.attach(part)

    with smtplib.SMTP(host=SERVER_SMTP_HOST, port=SERVER_SMTP_PORT, timeout=15) as s:
        if SMTP_USE_TLS:
            s.starttls()
        if SMTP_USERNAME:                      # login sirf tab, jab username diya ho
            s.login(SMTP_USERNAME, SMTP_PASSWORD)
        s.send_message(msg)
    return True


def fmt_dt(value):
    return value.strftime('%d %b %Y, %I:%M %p') if value else '-'


@celery_app.task
def send_daily_reminder(days_ahead=1):
    now = datetime.now()
    today_start = datetime.combine(date.today(), time.min)
    window_end = today_start + timedelta(days=days_ahead + 1)

    rows = (db.session.query(Booking, ExamSlot)
            .join(ExamSlot, Booking.slot_id == ExamSlot.slot_id)
            .filter(Booking.status == 'booked',
                    ExamSlot.slot_start_time >= now,
                    ExamSlot.slot_start_time < window_end)
            .order_by(ExamSlot.slot_start_time).all())

    per_student = {}
    for booking, slot in rows:
        student = booking.student
        if student.status != 'active':
            continue
        slot_day = slot.slot_start_time.date()
        if slot_day == date.today():
            when = 'Today'
        elif slot_day == date.today() + timedelta(days=1):
            when = 'Tomorrow'
        else:
            when = slot_day.strftime('%d %b %Y')
        per_student.setdefault(student.student_id, {'student': student, 'exams': []})['exams'].append({
            'exam_name': booking.exam.exam_name, 'exam_type': booking.exam.exam_type,
            'exam_mode': booking.exam.exam_mode, 'when': when,
            'start': fmt_dt(slot.slot_start_time), 'end': fmt_dt(slot.slot_end_time),
            'examiner': slot.examiner.name,
            'place': slot.Meeting_link or (slot.center.center_name if slot.center else '-'),
            'instructions': booking.exam.instructions or 'Please carry your college ID card and be ready 10 minutes early.',
        })

    sent, failed = 0, 0
    for item in per_student.values():
        student = item['student']
        try:
            html = render_template('daily_reminder.html', name=student.name, exams=item['exams'])
            send_email(student.user.email_id, 'Exam Reminder - Examination Management Portal', html, content='html')
            sent += 1
        except Exception as e:                
            failed += 1
            print(f'reminder failed for {student.user.email_id}: {e}')
    return f'Daily reminder: {sent} sent, {failed} failed'


@celery_app.task
def send_monthly_report(year=None, month=None):
    if year is None or month is None:
        last_day_prev = date.today().replace(day=1) - timedelta(days=1)
        year, month = last_day_prev.year, last_day_prev.month

    start = datetime(year, month, 1)
    end = datetime(year + 1, 1, 1) if month == 12 else datetime(year, month + 1, 1)

    admin = User.query.filter_by(role='admin').first()
    if not admin:
        return 'No admin user found'

    bookings = Booking.query.filter(Booking.booking_date >= start, Booking.booking_date < end).all()
    evaluations = Evaluation.query.filter(Evaluation.evaluation_date >= start,
                                          Evaluation.evaluation_date < end).all()

    per_exam = {}

    def row_for(exam):
        return per_exam.setdefault(exam.exam_id, {
            'exam_name': exam.exam_name, 'course_id': exam.course_id, 'status': exam.status,
            'bookings': 0, 'evaluated': 0, 'percentages': []})

    for b in bookings:
        row_for(b.exam)['bookings'] += 1
    for ev in evaluations:
        exam = ev.booking.exam
        row = row_for(exam)
        row['evaluated'] += 1
        if exam.max_marks:
            row['percentages'].append(ev.total_marks / exam.max_marks * 100)

    exam_rows = []
    for row in per_exam.values():
        pct = row.pop('percentages')
        row['avg_percentage'] = round(sum(pct) / len(pct), 1) if pct else None
        exam_rows.append(row)
    exam_rows.sort(key=lambda r: r['exam_name'])

    all_pct = [r['avg_percentage'] for r in exam_rows if r['avg_percentage'] is not None]
    
    now = datetime.now()
    students_evaluated = len({ev.student_id for ev in evaluations})
    completed_bookings = sum(1 for ev in evaluations if ev.booking.status == 'completed')

    conducted_slots = ExamSlot.query.filter(
        ExamSlot.slot_start_time >= start, ExamSlot.slot_start_time < end,
        ExamSlot.slot_start_time < now, ExamSlot.status != 'cancelled').all()
    exams_conducted = len({s.exam_id for s in conducted_slots})

    pending_evaluations = (db.session.query(Booking)
                           .join(ExamSlot, Booking.slot_id == ExamSlot.slot_id)
                           .filter(Booking.status == 'booked', ExamSlot.slot_end_time < now).count())

    top_examiners = [{'name': n, 'evaluations': c}
                     for n, c in Counter(ev.examiner.name for ev in evaluations).most_common(5)]

    summary = {
        'bookings_total': len(bookings),
        'bookings_active': sum(1 for b in bookings if b.status in ('booked', 'completed')),
        'bookings_cancelled': sum(1 for b in bookings if b.status == 'cancelled'),
        'evaluations_total': len(evaluations),
        'evaluations_published': sum(1 for ev in evaluations if ev.status == 'published'),
        'overall_avg': round(sum(all_pct) / len(all_pct), 1) if all_pct else None,
        'active_students': Student.query.filter_by(status='active').count(),
        'exams_total': ExamDetails.query.count(),
        'exams_conducted': exams_conducted,
        'students_evaluated': students_evaluated,
        'completed_bookings': completed_bookings,
        'pending_evaluations': pending_evaluations,
    }
    html = render_template('monthly_report.html', month_label=start.strftime('%B %Y'),
                           summary=summary, exams=exam_rows, top_examiners=top_examiners)
    send_email(admin.email_id, f'Monthly Exam Report - {start.strftime("%B %Y")}', html, content='html')
    return f'Monthly report for {start.strftime("%B %Y")} sent to admin'


def safe_cell(value):
   
    if isinstance(value, str) and value[:1] in ('=', '+', '-', '@'):
        return "'" + value
    return value


def build_history_csv(student):
    """Builds the student's booking history CSV. Returns (filename, data, total, published) or None."""
    bookings = Booking.query.filter_by(student_id=student.student_id).order_by(Booking.booking_date).all()
    if not bookings:
        return None

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(['Student ID', 'Examination Name', 'Course', 'Examination Date', 'Examiner',
                     'Marks Obtained', 'Max Marks', 'Booking Status', 'Result Status', 'Remarks'])
    published = 0
    for b in bookings:
        ev = b.evaluation
        show = ev is not None and ev.status == 'published'
        published += 1 if show else 0
        writer.writerow([safe_cell(x) for x in [
            student.student_id, b.exam.exam_name, b.exam.course.course_name,
            fmt_dt(b.slot.slot_start_time), b.slot.examiner.name,
            ev.total_marks if show else '', b.exam.max_marks if show else '',
            b.status, 'Published' if show else 'Not published',
            (ev.remarks or '') if show else '']])

    filename = f'exam_history_{student.student_id}_{date.today():%Y%m%d}.csv'
    data = buffer.getvalue().encode('utf-8-sig')
    return filename, data, len(bookings), published


@celery_app.task(ignore_result=True)
def export_student_history(student_id):
    student = db.session.get(Student, student_id)
    if not student:
        return 'Student not found'
    result = build_history_csv(student)
    if result is None:
        return 'No bookings found for the student'

    filename, data, total, published = result
    html = render_template('export.html', name=student.name, total_bookings=total,
                           published_results=published, filename=filename)
    send_email(student.user.email_id, 'Your Exam History (CSV)', html, content='html',
               attachment=(filename, data))
    return f'Exam history CSV sent to {student.user.email_id}'