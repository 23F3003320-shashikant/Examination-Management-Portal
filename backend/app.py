from models.models import db, User, Student, Examiner, Course, ExamCenter, ExamDetails, ExamRubric, ExamSlot, Booking, Evaluation, EvaluationDetail


from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///examination.db'
db.init_app(app)

    

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
