from flask import render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from app.extensions import db
from app.models import Student, Transaction
from . import main_bp

@main_bp.route('/')
@login_required
def dashboard():
    school = current_user.school
    students = Student.query.filter_by(school_id=school.id).all()
    total_collected = sum(sum(t.amount for t in s.transactions) for s in students)
    total_fees = sum(s.total_fees for s in students)
    total_outstanding = total_fees - total_collected
    return render_template('dashboard.html',
                           school=school,
                           students=students,
                           total_collected=total_collected,
                           total_outstanding=total_outstanding)



@main_bp.route('/students')
@login_required
def students():
    students = Student.query.filter_by(school_id=current_user.school_id).order_by(Student.full_name).all()
    return render_template('students.html', students=students)


@main_bp.route('/add-student', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        student = Student(
            full_name=request.form['full_name'],
            class_name=request.form['class_name'],
            total_fees=int(request.form['total_fees']),
            school_id=current_user.school_id
        )
        db.session.add(student)
        db.session.commit()
        flash('Student added successfully!')
        return redirect(url_for('main.students'))
    return render_template('add_student.html')


@main_bp.route('/student/<int:id>', methods=['GET', 'POST'])
@login_required
def student_detail(id):
    student = Student.query.get_or_404(id)
    # Security: ensure the student belongs to the current school
    if student.school_id != current_user.school_id:
        flash('Access denied.')
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        amount = int(request.form['amount'])
        if amount <= 0:
            flash('Amount must be positive.')
            return redirect(url_for('main.student_detail', id=id))
        method = request.form.get('method', 'Cash')
        txn = Transaction(
            student_id=student.id,
            amount=amount,
            payment_method=method
        )
        db.session.add(txn)
        db.session.commit()
        flash('Payment recorded successfully!')
        return redirect(url_for('main.student_detail', id=id))

    return render_template('student_detail.html', student=student)


@main_bp.route('/student/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_student(id):
    student = Student.query.get_or_404(id)
    if student.school_id != current_user.school_id:
        flash('Access denied.')
        return redirect(url_for('main.dashboard'))

    if request.method == 'POST':
        student.full_name = request.form['full_name']
        student.class_name = request.form['class_name']
        student.total_fees = int(request.form['total_fees'])
        db.session.commit()
        flash('Student updated!')
        return redirect(url_for('main.students'))
    return render_template('edit_student.html', student=student)