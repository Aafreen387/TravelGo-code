from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from app.services.dynamodb_service import get_user_by_email, create_user

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        existing_user = get_user_by_email(email)
        if existing_user:
            flash('Email already registered. Please login.', 'danger')
            return redirect(url_for('auth.login'))

        password_hash = generate_password_hash(password)
        user_id = create_user(name, email, password_hash)
        
        # Auto-login
        session['user_id'] = user_id
        session['user_name'] = name
        session['user_email'] = email
        flash('Registration successful! Welcome to TravelGo.', 'success')
        return redirect(url_for('search.home'))

    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = get_user_by_email(email)
        if user and check_password_hash(user['PasswordHash'], password):
            session['user_id'] = user['UserID']
            session['user_name'] = user['Name']
            session['user_email'] = user['Email']
            flash('Logged in successfully.', 'success')
            return redirect(url_for('search.home'))
        else:
            flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('search.home'))
