from flask import Flask, render_template, request, redirect, url_for, flash, jsonify,Response,make_response, session as flask_session,send_from_directory, send_file
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from sqlalchemy import asc,desc,create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session,sessionmaker
from config import Config
from functools import wraps
from dotenv import load_dotenv
from flask import send_file
from openpyxl.styles import Font # type: ignore
from openpyxl.utils import get_column_letter
from datetime import datetime
from flask import Flask, render_template, request, send_file
from io import StringIO, BytesIO
from datetime import datetime
from database import Login, Student, Staff, Skills, StudentSkills, SystemConfig, Education, Experience, Projects, session, engine
import re,os, json, openpyxl, decimal, csv, zipfile 
from scrape_internships import scrape_foundit_internships
from scrape_jobs import scrape_foundit_jobs
from scrape_courses import get_course_info

load_dotenv()

# Function to check if file has allowed extension
def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png', 'docx', 'xlsx', 'txt'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Initialize Flask app with correct paths
app = Flask(__name__, static_folder="static", template_folder="templates")  


DATABASE_URL = "sqlite:///university.db"  # Change this to your actual DB
engine = create_engine(DATABASE_URL)

# Create a session factory
Session = sessionmaker(bind=engine)

app.secret_key = 'your_secret_key'  # Required for flashing messages

# Load configuration settings from config.py
app.config.from_object(Config)

# Register json.loads as a Jinja filter
app.jinja_env.filters["loads"] = json.loads

mail = Mail(app)
serializer = URLSafeTimedSerializer(app.secret_key)

def nocache(view):
    @wraps(view)
    def no_cache(*args, **kwargs):
        response = make_response(view(*args, **kwargs))
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    return no_cache

@app.route('/')
@nocache
def index():
    return render_template('front.html')


@app.route('/check_email_exists', methods=['POST'])
def check_email_exists():
    data = request.get_json()
    email = data.get('email').strip()
    user = session.query(Login).filter_by(email=email).first()
    
    if user:
        return jsonify({'status': 'error', 'message': 'This email is already registered.'})
    else:
        return jsonify({'status': 'success', 'message': 'Email is available.'})
    
def send_email2(recipient, verify_link):
    msg = Message('Verify Your Email - Praavinya: Placement and Career Suite',
                  sender='praavinya.ai@gmail.com',
                  recipients=[recipient])
    msg.body = f"""
        Hi,

        Thank you for signing up for AI Resume.

        Please click the link below to verify your email and complete your registration:

        {verify_link}

        This link will expire in 1 hour.

        If you did not sign up, please ignore this email.

        Best regards,  
        Team Praavinya
    """
    mail.send(msg)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['full_name'].strip().title()
        email = request.form['email']
        password = request.form['password']
        
        # Check if the email already exists in the database
        existing_user = session.query(Login).filter_by(email=email).first()
        if existing_user:
            flash('Email already exists. Please try logging in.', 'error')
            return redirect(url_for('register'))
        else:
            flash('')
        # Create token with all info
        data = {'full_name': username, 'email': email, 'password': generate_password_hash(password)}
        token = serializer.dumps(data, salt='email-verification')

        verify_link = url_for('verify_register', token=token, _external=True)
        send_email2(email, verify_link)

        flash('A verification email has been sent. Please check your inbox.', 'info')
        return redirect(url_for('login'))

    return render_template('signup.html')

@app.route('/verify_register/<token>')
def verify_register(token):
    try:
        data = serializer.loads(token, salt='email-verification', max_age=3600)
    except Exception as e:
        flash("Verification link is invalid or expired.", 'error')
        return redirect(url_for('register'))

    # Check again in case someone registered in between
    if session.query(Login).filter_by(email=data['email']).first():
        flash('This email is already registered.', 'error')
        return redirect(url_for('login'))

    # Save the user to DB
    login_data = Login(
        full_name=data['full_name'],
        email=data['email'],
        password=data['password']
    )

    session.add(login_data)
    try:
        session.commit()
        flash("Email verified and registration complete. Please login.", 'success')
        return redirect(url_for('login'))
    except Exception as e:
        session.rollback()
        flash(f"Error finalizing registration: {e}", 'error')
        return redirect(url_for('register'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        role = request.form.get('role')  # Get the role (student or staff)

        # Query the user based on the entered email
        user = session.query(Login).filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            flask_session['user_email'] = user.email

            if role == 'student':
                if user.first_login:
                    user.first_login = False  # Update first_login to False
                    session.commit()
                    return redirect(url_for('studentprofile1'))  # Redirect to student profile
                return redirect(url_for('homepage'))
            elif role == 'staff':
                if user.is_admin:
                    return redirect(url_for('homeadmin'))  # Redirect to admin home
                else:
                    if user.first_login:
                        user.first_login = False  # Update first_login to False
                        session.commit()
                        return redirect(url_for('staffprofile'))
                    return redirect(url_for('homestaff')) 
            else:
                flash('Invalid role!', 'error')
                return redirect(url_for('login'))
        else:
            flash('Either Invalid email/password or credentials not verified', 'error')
            return redirect(url_for('login'))

    return render_template('login.html')

@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.json.get('email')  # Access the email sent in the JSON payload
        
        # Check if email ends with @banasthali.in
        if not email.endswith('@banasthali.in'):
            return jsonify({
                'status': 'error',
                'message': 'Only Banasthali emails are allowed!'
            })
                
        user = session.query(Login).filter_by(email=email).first()

        if user:
            token = serializer.dumps(email, salt='password-reset')
            reset_link = url_for('reset_password', token=token, _external=True)

            send_email(email, reset_link)
            return jsonify({
                'status': 'success',
                'message': 'Password reset link sent to your email!'
            })
        else:
            return jsonify({
                'status': 'error',
                'message': 'Email not found!'
            })

    return render_template('forgot_password.html')

@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        email = serializer.loads(token, salt='password-reset', max_age=3600)
    except Exception as e:
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        if new_password != confirm_password:
            return render_template('reset_password.html', token=token)
        
        user = session.query(Login).filter_by(email=email).first()
        
        if user:
            user.password = generate_password_hash(new_password)
            session.commit()
            
            return redirect(url_for('login'))
        else:
            return redirect(url_for('forgot_password'))

    return render_template('reset_password.html', token=token)

def send_email(recipient, reset_link):
    msg = Message('Password Reset Request',
                  sender='praavinya.ai@gmail.com',
                  recipients=[recipient])
    msg.body = f"Please use the following link to reset your password: {reset_link}\n\nThis link will expire in 1 hour."
    mail.send(msg)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/help')
def help():
    return render_template('help.html')


#UPLOAD FOLDER ROUTES..........
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    uploads_dir = os.path.join(app.root_path, 'uploads')
    return send_from_directory(uploads_dir, filename)

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])


#STUDENT ROUTES.........
def add_student_skills(session: Session, student_roll_no: int, skills_string: str): # type: ignore
    skill_ids = [int(skill_id) for skill_id in skills_string.split('+') if skill_id.isdigit()]
    
    session.query(StudentSkills).filter_by(student_id=student_roll_no).delete()

    # Add new skill mappings
    for skill_id in skill_ids:
        student_skill = StudentSkills(student_id=student_roll_no, skill_id=skill_id)
        session.add(student_skill)

    session.commit()

def save_file(file, field_suffix, roll_no):
    """Saves uploaded file in uploads/ with roll_no prefix"""
    if file and allowed_file(file.filename):
        filename = f"{roll_no}_{field_suffix}.pdf"  # Use roll_no instead of student.roll_no
        file_path = os.path.join('uploads', filename)  # Ensure correct folder
        os.makedirs(os.path.dirname(file_path), exist_ok=True)  # Create directory if missing
        file.save(file_path)
        return f"uploads/{filename}".replace('\\', '/')  # Store forward-slash path
    return ''

@app.route('/studentprofile1', methods=['GET', 'POST'])
@nocache
def studentprofile1():
    if 'user_email' not in flask_session:
        flash("Please log in first!", "error")
        return redirect(url_for('login'))

    user_email = flask_session.get('user_email')
    skills = session.query(Skills).all()  # Fetch all available skills

    if request.method == 'POST':
        try:
            form_data = request.form.to_dict()  # Store entered data
            errors = {}

            required_fields = ['roll_no', 'enrolment_no', 'first_name', 'ID', 'program', 'section','branch', 'batch','father_name','mother_name', 'phone_no', 'address']

            for field in required_fields:
                if not form_data.get(field, '').strip():
                    errors[field] = "This field is required"

            if errors:
                flash("Please fill all theee required fields.","error")
                return render_template('studentprofile1.html', skills=skills, form_data=form_data, errors=errors)


            roll_no = request.form['roll_no']
            enrolment_no = request.form.get('enrolment_no', '').strip().upper()
            first_name = request.form['first_name'].strip().title()
            middle_name = request.form.get('middle_name', '').strip().title()
            last_name = request.form.get('last_name', '').strip().title()
            student_id = request.form['ID'].strip().upper()
            program = request.form['program']
            section = request.form['section']
            branch = request.form['branch']
            batch = request.form['batch']
            father_name = request.form.get('father_name', '').strip().title() 
            mother_name = request.form.get('mother_name', '').strip().title()  
            phone_no = request.form['phone_no']
            address = request.form['address'].strip()
            full_name = f"{first_name} {last_name}".strip()

            selected_skills = request.form.getlist('skills')  # Get selected skills (list of skill_ids)
            new_skills = request.form.getlist('new_skills[]')  # Get multiple new skills
            
            # Process new skills and add them to the database
            for skill_name in new_skills:
                if skill_name.strip():  # Avoid empty input
                    existing_skill = session.query(Skills).filter_by(skill_name=skill_name.strip()).first()
                    if not existing_skill:
                        new_skill_entry = Skills(skill_name=skill_name.strip().capitalize())  
                        session.add(new_skill_entry)
                        session.commit()
                        selected_skills.append(str(new_skill_entry.skill_id))  # Append new skill ID
            
            # Filter out invalid entries like "other"
            selected_skills = [int(skill_id) for skill_id in selected_skills if skill_id.isdigit()]

            skills_string = '+'.join(map(str, selected_skills))

            def save_file(file, field_suffix):
                if file and allowed_file(file.filename):
                    filename = f"{roll_no}_{field_suffix}.pdf"
                    file_path = os.path.join('uploads', filename)
                    file.save(file_path)
                    return file_path
                return None

            resume_pdf_path = save_file(request.files.get('resume_pdf'), 'resume')
            aadhar_card_path = save_file(request.files.get('aadhar_card'), 'aadhar_card')
            result_10th_path = save_file(request.files.get('result_10th'), '10th_result')
            result_12th_path = save_file(request.files.get('result_12th'), '12th_result')
            latest_sem_marksheet_path = save_file(request.files.get('latest_sem_marksheet'), 'latest_sem_marksheet')

            new_student = Student(
                roll_no=roll_no,
                enrolment_no=enrolment_no,
                first_name=first_name,
                middle_name=middle_name,
                last_name=last_name,
                name=full_name,
                ID=student_id,
                program=program,
                section=section,
                branch=branch,
                batch=batch,
                father_name=father_name,
                mother_name=mother_name,
                phone_no=phone_no,
                email=user_email,  
                address=address,
                skills=skills_string,
                resume_pdf=resume_pdf_path,
                aadhar_card=aadhar_card_path,
                result_10th=result_10th_path,
                result_12th=result_12th_path,
                latest_sem_marksheet=latest_sem_marksheet_path
            )
            session.add(new_student)

            session.commit()
            add_student_skills(session, roll_no, skills_string)

            user = session.query(Login).filter_by(email=user_email).first()
            if user:
                user.first_login = False

            session.commit()

            flash("Profile details submitted successfully!", "success")
            return redirect(url_for('studentprofile2'))

        except Exception as e:
            session.rollback()
            flash(f"An error occurred: {str(e)}", 'error')
            return redirect(url_for('studentprofile1'))
    return render_template('studentprofile1.html', skills=skills,selected_skills=[], form_data={}, errors={})


@app.route('/studentprofile2', methods=['GET', 'POST'])
@nocache
def studentprofile2():
    if 'user_email' not in flask_session:
        flash("Please log in first!", "error")
        return redirect(url_for('login'))
    

    user_email = flask_session.get('user_email')
    student = session.query(Student).filter_by(email=user_email).first()

    if not student:
        flash("Please complete your basic profile first.", 'error')
        return redirect(url_for('studentprofile1'))

    # Function to replace None with an empty string for display
    def clean_value(value):
        return value if value is not None else ''

    def clean_unique_field(value):
            return value.strip() if value.strip() else None
    
    def clean_numeric(value, default=None):
        if not value or str(value).strip().lower() == "none":  
            return default  
        try:
            return float(value)  
        except ValueError:
            return default  

    def clean_integer(value, default=None):
        if value is None:
            return default
        return int(value) if str(value).strip().isdigit() else default

    # Function to save uploaded files
    def save_file(file, field_suffix, roll_no):
        if file and allowed_file(file.filename):
            filename = f"{roll_no}_{field_suffix}.pdf"
            file_path = os.path.join('uploads', filename)
            file.save(file_path)
            return file_path
        return None

    # Fetch uploaded PDFs including Internship/Placement Docs
    student_pdfs = {
        "two_months_internship_document": clean_value(student.two_months_internship_document),
        "six_months_internship_document": clean_value(student.six_months_internship_document),
        "full_time_placement_document": clean_value(student.full_time_placement_document)
    }

    # Ensure sgpa_values dictionary exists
    sgpa_values = {f"sgpa_{i}": clean_numeric(getattr(student, f"sgpa_{i}", '')) for i in range(1, 9)}

    # Ensure academic_values dictionary exists
    academic_values = {
        "x_total_marks": clean_numeric(student.x_total_marks),
        "x_marks_obtained": clean_numeric(student.x_marks_obtained),
        "x_percentage": clean_numeric(student.x_percentage),
        "x_year_of_passing": clean_integer(student.x_year_of_passing),
        "x_board": clean_value(student.x_board),
        "xii_total_marks": clean_numeric(student.xii_total_marks),
        "xii_marks_obtained": clean_numeric(student.xii_marks_obtained),
        "xii_percentage": clean_numeric(student.xii_percentage),
        "xii_year_of_passing": clean_integer(student.xii_year_of_passing),
        "xii_board": clean_value(student.xii_board)
    }

    # Ensure internship_values dictionary exists
    internship_values = {
        "two_months_internship": clean_value(student.two_months_internship),
        "two_months_internship_company": clean_value(student.two_months_internship_company),
        "two_months_internship_stipend": clean_numeric(student.two_months_internship_stipend),
        "two_months_internship_document": clean_value(student.two_months_internship_document),
        "six_months_internship": clean_value(student.six_months_internship),
        "six_months_internship_company": clean_value(student.six_months_internship_company),
        "six_months_internship_stipend": clean_numeric(student.six_months_internship_stipend),
        "six_months_internship_document": clean_value(student.six_months_internship_document),
        "full_time_placement": clean_value(student.full_time_placement),
        "full_time_placement_company": clean_value(student.full_time_placement_company),
        "full_time_placement_package": clean_numeric(student.full_time_placement_package),
        "full_time_placement_document": clean_value(student.full_time_placement_document)
    }

    # General student data
    student_data = {
        "whatsapp_no": clean_value(student.whatsapp_no),
        "personal_email": clean_value(student.personal_email),
        "parents_contact": clean_value(student.parents_contact),
        "landline_no": clean_value(student.landline_no),
        "district": clean_value(student.district),
        "state": clean_value(student.state),
        "pin_code": clean_integer(student.pin_code),
        "aadhar_number": clean_value(student.aadhar_number),
        "pan_number": clean_value(student.pan_number),
        "passport_number": clean_value(student.passport_number),
        "cgpa": clean_numeric(student.cgpa)
    }

    if request.method == 'POST':
        try:
            flask_session['roll_no'] = student.roll_no
            session.modified = True

            # Update student details
            student.pin_code = clean_integer(request.form.get('pin_code'))  
            student.cgpa = clean_numeric(request.form.get('cgpa'))  
            student.district = request.form.get('district')
            student.state = request.form.get('state')
            student.parents_contact = request.form.get('parents_contact')
            student.landline_no = request.form.get('landline_no')
            student.whatsapp_no = clean_unique_field(request.form.get("whatsapp_no", ""))
            student.personal_email = clean_unique_field(request.form.get("personal_email", ""))
            student.aadhar_number = clean_unique_field(request.form.get("aadhar_number", ""))
            student.pan_number = clean_unique_field(request.form.get("pan_number", ""))
            student.passport_number = clean_unique_field(request.form.get("passport_number", ""))

            dob_str = request.form.get('dob', '').strip()
            if dob_str:
                try:
                    student.dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
                except ValueError:
                    flash("Invalid date format. Please use YYYY-MM-DD.", 'error')
                    return redirect(url_for('studentprofile2'))
            else:
                student.dob = None  # Ensure None is set if no date is provided

            # Update SGPA values
            for i in range(1, 9):
                setattr(student, f"sgpa_{i}", clean_numeric(request.form.get(f"sgpa_{i}")))

            # Update Academic Details
            student.x_total_marks = clean_numeric(request.form.get('x_total_marks'))
            student.x_marks_obtained = clean_numeric(request.form.get('x_marks_obtained'))
            student.x_percentage = clean_numeric(request.form.get('x_percentage'))
            student.x_year_of_passing = clean_integer(request.form.get('x_year_of_passing'))
            student.x_board = request.form.get('x_board', '').strip() or None
            student.xii_total_marks = clean_numeric(request.form.get('xii_total_marks'))
            student.xii_marks_obtained = clean_numeric(request.form.get('xii_marks_obtained'))
            student.xii_percentage = clean_numeric(request.form.get('xii_percentage'))
            student.xii_year_of_passing = clean_integer(request.form.get('xii_year_of_passing'))
            student.xii_board = request.form.get('xii_board', '').strip() or None

            # Update Internship Documents if provided
            student.two_months_internship_document = save_file(request.files.get('two_months_internship_document'), 'two_months_internship', student.roll_no) or student.two_months_internship_document
            student.six_months_internship_document = save_file(request.files.get('six_months_internship_document'), 'six_months_internship', student.roll_no) or student.six_months_internship_document
            student.full_time_placement_document = save_file(request.files.get('full_time_placement_document'), 'full_time_placement', student.roll_no) or student.full_time_placement_document

            session.commit()

            return redirect(url_for('homepage'))  # First-time user → Homepage
            

        except Exception as e:
            session.rollback()
            flash(f"An error occurred: {str(e)}", 'error')
            return redirect(url_for('studentprofile2'))

    return render_template(
        'studentprofile2.html',
        student=student,
        sgpa_values=sgpa_values,
        academic_values=academic_values,
        internship_values=internship_values,
        student_data=student_data,
        student_pdfs=student_pdfs,
        current_year=datetime.now().year
    )

@app.route('/homepage')
@nocache
def homepage():
    user_email = flask_session.get('user_email') 
    student = session.query(Student).filter_by(email=user_email).first()

    return render_template('homepage.html', student=student)

@app.route('/studentaccount')
@nocache
def studentaccount():
    user_email = flask_session.get('user_email') 
    student_member = session.query(Student).filter_by(email=user_email).first()

    if not student_member:
        flash('Student details not found. Please contact support.', 'error')
        return redirect(url_for('homepage'))

    return render_template('studentaccount.html', student=student_member)

@app.route('/editprofile', methods=['GET', 'POST'])
@nocache
def editprofile():
    if 'user_email' not in flask_session:
        flash("Please log in first!", "error")
        return redirect(url_for('login'))

    user_email = flask_session.get('user_email')
    student = session.query(Student).filter_by(email=user_email).first()
    
    if not student:
        flash("Student record not found!", 'error')
        return redirect(url_for('homepage'))

    # Function to replace None with an empty string for display
    def clean_value(value):
        return value if value is not None else ''

    # Function to handle float fields (CGPA, SGPA, percentages)
    def clean_numeric(value, default=None):
        """Converts value to float, preserving decimal places."""
        if value is None:
            return default  
        if isinstance(value, (decimal.Decimal, int, float)):  
            return round(float(value), 2)  # Ensure it keeps 2 decimal places
        if isinstance(value, str) and value.strip().lower() == "none":  
            return default  
        try:
            return round(float(value), 2)  
        except ValueError:
            return default    
 

    # Function to handle integer fields (marks, pin_code, etc.)
    def clean_integer(value, default=None):
        """Converts value to int, returns default if empty or invalid."""
        if value is None:  # Handle None case explicitly
            return default
        return int(value) if str(value).strip().isdigit() else default

    # Fetch all available skills
    skills_list = session.query(Skills).all()

    selected_skills = student.skills.split('+') if student.skills else []
    selected_skill_ids = request.form.getlist('skills')
    student.skills = '+'.join(selected_skill_ids)
    

    new_skills = request.form.getlist('new_skills[]')  # Get multiple new skills
    # Process new skills and add them to the database
    if new_skills:
        new_skill_names = [skill.strip() for skill in new_skills.split(',') if skill.strip()]
        for skill_name in new_skill_names:
            existing_skill = Skills.query.filter_by(skill_name=skill_name).first()
            if not existing_skill:
                new_skill = Skills(skill_name=skill_name)
                session.add(new_skill)
                session.flush()
            selected_skill_ids.append(str(new_skill.skill_id))
        student.skills = '+'.join(selected_skill_ids)


    def to_boolean(value):
        """Convert form input to boolean (True/False)."""
        return value.lower() in ['true', '1', 'yes', 'on'] if isinstance(value, str) else bool(value)

    # Fetch uploaded PDFs including Internship/Placement Docs
    student_pdfs = {
        "resume_pdf": clean_value(student.resume_pdf),
        "aadhar_card": clean_value(student.aadhar_card),
        "result_10th": clean_value(student.result_10th),
        "result_12th": clean_value(student.result_12th),
        "latest_sem_marksheet": clean_value(student.latest_sem_marksheet),
        "two_months_internship_document": clean_value(student.two_months_internship_document),
        "six_months_internship_document": clean_value(student.six_months_internship_document),
        "full_time_placement_document": clean_value(student.full_time_placement_document)
    }

    # Ensure sgpa_values dictionary exists
    sgpa_values = {f"sgpa_{i}": clean_numeric(str(getattr(student, f"sgpa_{i}", ''))) for i in range(1, 9)}

    # Ensure academic_values dictionary exists
    academic_values = {
        "x_total_marks": clean_numeric(student.x_total_marks),
        "x_marks_obtained": clean_numeric(student.x_marks_obtained),
        "x_percentage": clean_numeric(student.x_percentage),  # Fixed
        "x_year_of_passing": clean_numeric(student.x_year_of_passing),
        "x_board": clean_value(student.x_board),  # Board should be a string
        "xii_total_marks": clean_numeric(student.xii_total_marks),
        "xii_marks_obtained": clean_numeric(student.xii_marks_obtained),
        "xii_percentage": clean_numeric(student.xii_percentage),  # Fixed
        "xii_year_of_passing":clean_numeric(student.xii_year_of_passing),
        "xii_board": clean_value(student.xii_board)  # Board should be a string
    }

    # Ensure internship_values dictionary exists
    internship_values = {
        "two_months_internship": clean_value(student.two_months_internship),
        "two_months_internship_company": clean_value(student.two_months_internship_company),
        "two_months_internship_stipend": clean_numeric(student.two_months_internship_stipend),
        "six_months_internship": clean_value(student.six_months_internship),
        "six_months_internship_company": clean_value(student.six_months_internship_company),
        "six_months_internship_stipend": clean_numeric(student.six_months_internship_stipend),
        "full_time_placement": clean_value(student.full_time_placement),
        "full_time_placement_company": clean_value(student.full_time_placement_company),
        "full_time_placement_package": clean_numeric(student.full_time_placement_package),
    }

    # General student data
    student_data = {
        "whatsapp_no": clean_value(student.whatsapp_no),
        "personal_email": clean_value(student.personal_email),
        "parents_contact": clean_value(student.parents_contact),
        "landline_no": clean_value(student.landline_no),
        "district": clean_value(student.district),
        "state": clean_value(student.state),
        "pin_code": clean_integer(student.pin_code),
        "aadhar_number": clean_value(student.aadhar_number),
        "pan_number": clean_value(student.pan_number), 
        "dob": clean_value(student.dob),
        "phone_no": clean_value(student.phone_no),
        "passport_number": clean_value(student.passport_number),
        "cgpa": clean_numeric(student.cgpa),
        "address": clean_value(student.address)
    }

    if request.method == 'POST':
        try:
            flask_session['roll_no'] = student.roll_no  
            session.modified = True

            # Update student details
            student.pin_code = clean_integer(request.form.get('pin_code'))  
            student.aadhar_number = request.form.get('aadhar_number', '').strip() or None  
            student.pan_number = request.form.get('pan_number', '').strip() or None  
            student.passport_number = request.form.get('passport_number', '').strip() or None  
            student.cgpa = request.form.get('cgpa','').strip() or None
            student.address = request.form.get('address', '').strip() or None  
            student.whatsapp_no = request.form.get('whatsapp_no', '').strip() or None
            student.personal_email = request.form.get('personal_email', '').strip() or None
            student.parents_contact = request.form.get('parents_contact', '').strip() or None
            student.landline_no = request.form.get('landline_no', '').strip() or None
            student.district = request.form.get('district', '').strip() or None
            student.state = request.form.get('state', '').strip() or None
            dob_str = request.form.get('dob', '').strip()
            student.dob = datetime.strptime(dob_str, '%Y-%m-%d').date() if dob_str else None

            student.phone_no = request.form.get('phone_no', '').strip() or None

            for i in range(1, 9):
                setattr(student, f"sgpa_{i}", clean_numeric(request.form.get(f'sgpa_{i}')))

            # Update CGPA (Keeps 2 decimal places)
            student.cgpa = request.form.get('cgpa','').strip() or None

            # Update Academic Details (Keeps 2 decimal places)
            student.x_total_marks = request.form.get('x_total_marks','').strip() or None
            student.x_marks_obtained = request.form.get('x_marks_obtained', '').strip() or None
            student.x_percentage = request.form.get('x_percentage', '').strip() or None
            student.x_year_of_passing = request.form.get('x_year_of_passing', '').strip() or None
            student.xii_total_marks = request.form.get('xii_total_marks', '').strip() or None
            student.xii_marks_obtained = request.form.get('xii_marks_obtained', '').strip() or None
            student.xii_percentage = request.form.get('xii_percentage', '').strip() or None
            student.xii_year_of_passing = request.form.get('xii_year_of_passing', '').strip() or None

            student.x_board = request.form.get('x_board', '').strip() or None
            student.xii_board = request.form.get('xii_board', '').strip() or None

            # Convert Internship & Placement fields to Boolean
            student.two_months_internship = to_boolean(request.form.get('two_months_internship', 'false'))
            student.six_months_internship = to_boolean(request.form.get('six_months_internship', 'false'))
            student.full_time_placement = to_boolean(request.form.get('full_time_placement', 'false'))

            student.two_months_internship_stipend = request.form.get('two_months_internship_stipend', '').strip() or None
            student.six_months_internship_stipend = request.form.get('six_months_internship_stipend', '').strip() or None
            student.full_time_placement_package = request.form.get('full_time_internship_stipend', '').strip() or None


            student.two_months_internship_company = request.form.get('two_months_internship_company', '').strip() or None
            student.six_months_internship_company = request.form.get('six_months_internship_company', '').strip() or None
            student.full_time_placement_company = request.form.get('full_time_placement_company', '').strip() or None

            # Update File Uploads (Resume, Aadhar, Marksheets)
            student.resume_pdf = save_file(request.files.get('resume_pdf'), 'resume', student.roll_no) or student.resume_pdf
            student.aadhar_card = save_file(request.files.get('aadhar_card'), 'aadhar', student.roll_no) or student.aadhar_card
            student.result_10th = save_file(request.files.get('result_10th'), '10th_result', student.roll_no) or student.result_10th
            student.result_12th = save_file(request.files.get('result_12th'), '12th_result', student.roll_no) or student.result_12th
            student.latest_sem_marksheet = save_file(request.files.get('latest_sem_marksheet'), 'latest_marksheet', student.roll_no) or student.latest_sem_marksheet
            
            student.two_months_internship_document = save_file(request.files.get('two_months_internship_document'), 'two_months_internship', student.roll_no) or student.two_months_internship_document
            student.six_months_internship_document = save_file(request.files.get('six_months_internship_document'), 'six_months_internship', student.roll_no) or student.six_months_internship_document
            student.full_time_placement_document = save_file(request.files.get('full_time_placement_document'), 'full_time_placement', student.roll_no) or student.full_time_placement_document

            # Update Selected Skills
            selected_skills = request.form.getlist('skills')
            session.query(StudentSkills).filter_by(student_id=student.roll_no).delete()  # Remove old skills

            for skill_id in selected_skills:
                session.add(StudentSkills(student_id=student.roll_no, skill_id=int(skill_id)))

            # Commit Changes
            session.add(student) 
            session.commit()

            flash("Profile updated successfully!", 'success')
            return redirect(url_for('studentaccount'))

        except Exception as e:
            session.rollback() 
            flash(f"An error occurred: {str(e)}", 'error')
            return redirect(url_for('editprofile'))

    return render_template(
        'editprofile.html',
        student=student,
        sgpa_values=sgpa_values,
        academic_values=academic_values,
        internship_values=internship_values,
        student_data=student_data,
        student_pdfs=student_pdfs,
        skills=skills_list, 
        selected_skills=selected_skills,
        current_year=datetime.now().year
    )

@app.route('/complete_profile', methods=['GET', 'POST'])
def complete_profile():
    if request.method == 'GET':
        user_email = flask_session.get('user_email')
        if not user_email:
            flash("Please log in to view your profile.", "warning")
            return redirect(url_for('login'))

        user = session.query(Student).filter_by(email=user_email).first()
        if not user:
            flash("User not found. Please log in again.", "danger")
            return redirect(url_for('login'))

        student_roll = user.roll_no

        projects = session.query(Projects).filter_by(student_id=student_roll).all()
        experiences = session.query(Experience).filter_by(student_id=student_roll).all()
        education = session.query(Education).filter_by(student_id=student_roll).all()

        # Convert JSON descriptions into lists before passing to template
        for project in projects:
            try:
                project.description_points = json.loads(project.description) if project.description else []
            except json.JSONDecodeError:
                project.description_points = project.description.split("\n") if project.description else []

        for experience in experiences:
            try:
                experience.description_points = json.loads(experience.description) if experience.description else []
            except json.JSONDecodeError:
                experience.description_points = experience.description.split("\n") if experience.description else []

        for edu in education:
            try:
                edu.description_points = json.loads(edu.description) if edu.description else []
            except json.JSONDecodeError:
                edu.description_points = edu.description.split("\n") if edu.description else []

        no_records = not (projects or experiences or education)


        return render_template(
            'complete_profile.html',
            projects=projects,
            experiences=experiences,
            education=education,
            no_records=no_records,
            user=user
        )

    elif request.method == 'POST':
        user_email = flask_session.get('user_email')
        if not user_email:
            flash("Please log in to update your profile.", "warning")
            return redirect(url_for('login'))

        user = session.query(Student).filter_by(email=user_email).first()
        if not user:
            flash("User not found. Please log in again.", "danger")
            return redirect(url_for('login'))

        student_roll = user.roll_no

        projects = request.form.getlist('projects[][title]')
        project_start_dates = request.form.getlist('projects[][start_date]')
        project_end_dates = request.form.getlist('projects[][end_date]')
        project_descriptions = request.form.getlist('projects[][description]')

        for i in range(len(projects)):
            last_project = session.query(Projects).filter(Projects.student_id == student_roll).order_by(Projects.project_id.desc()).first()
            new_project_number = 1 if not last_project else int(last_project.project_id.split('_P')[-1]) + 1
            new_project_id = f"{student_roll}_P{new_project_number}"

            # Convert newlines to a JSON array format
            project_description_points = project_descriptions[i].strip().split("\n")
            project_description_json = json.dumps(project_description_points)

            new_project = Projects(
                project_id=new_project_id,
                title=projects[i],
                start_date=project_start_dates[i],
                end_date=project_end_dates[i],
                description=project_description_json,
                student_id=student_roll
            )
            session.add(new_project)

        # -------------- Handling Experiences --------------
        experience_companies = request.form.getlist('experience[][company_name]') 
        experience_roles = request.form.getlist('experience[][role]')
        experience_start_dates = request.form.getlist('experience[][start_date]')
        experience_end_dates = request.form.getlist('experience[][end_date]')
        experience_descriptions = request.form.getlist('experience[][description]')

        for i in range(len(experience_companies)):
            last_experience = session.query(Experience).filter(Experience.student_id == student_roll).order_by(Experience.exp_id.desc()).first()
            new_experience_number = 1 if not last_experience else int(last_experience.exp_id.split('_E')[-1]) + 1
            new_experience_id = f"{student_roll}_E{new_experience_number}"

            experience_description_points = experience_descriptions[i].strip().split("\n")
            experience_description_json = json.dumps(experience_description_points)

            new_experience = Experience(
                exp_id=new_experience_id,
                company_name=experience_companies[i],
                role=experience_roles[i],
                start_date=experience_start_dates[i],
                end_date=experience_end_dates[i],
                description=experience_description_json,
                student_id=student_roll
            )
            session.add(new_experience)
        
        education = request.form.getlist('education[][institution_name]')
        education_degrees = request.form.getlist('education[][degree]')
        education_fields = request.form.getlist('education[][field_of_study]')
        education_start_dates = request.form.getlist('education[][start_date]')
        education_end_dates = request.form.getlist('education[][end_date]')
        education_cgpas = request.form.getlist('education[][cgpa]')
        education_descriptions = request.form.getlist('education[][description]')

        for i in range(len(education)):
            last_education = session.query(Education).filter(Education.student_id == student_roll).order_by(Education.edu_id.desc()).first()
            new_education_number = 1 if not last_education else int(last_education.edu_id.split('_ED')[-1]) + 1
            new_education_id = f"{student_roll}_ED{new_education_number}"

            # Ensure description exists, normalize line breaks
            raw_description = education_descriptions[i] if i < len(education_descriptions) else ""
            education_description_points = raw_description.replace("\r\n", "\n").split("\n")  # Normalize line breaks
            education_description_json = json.dumps(education_description_points)

            new_education = Education(
                edu_id=new_education_id,
                institution_name=education[i],
                degree=education_degrees[i],
                field_of_study=education_fields[i],
                start_date=education_start_dates[i],
                end_date=education_end_dates[i],
                cgpa=education_cgpas[i],
                description=education_description_json,
                student_id=student_roll
            )
            session.add(new_education)

        session.commit()
        flash("Profile Updated Successfully!", "success")
        return redirect(url_for('complete_profile'))

#RECOMMENDATION ROUTES.........
@app.route('/job_recommendations')
def job_recommendations():
    return render_template('jobs.html')

@app.route('/search_jobs', methods=['POST'])
def search_jobs():
    search_query = request.form.get("search_query")
    if not search_query:
        return jsonify({"error": "Please enter a search query."})

    jobs = scrape_foundit_jobs(search_query)
    return jsonify(jobs)

@app.route('/internship_recommendations')
def internship_recommendations():
    return render_template('internships.html')

@app.route('/search_internships', methods=['POST'])
def search_internships():
    search_query = request.form.get("search_query")
    if not search_query:
        return jsonify({"error": "Please enter a search query."})
    
    internships = scrape_foundit_internships(search_query)
    return jsonify(internships)

@app.route('/course_recommendations')
def course_recommendations():
    return render_template('courses.html')

@app.route('/search_courses', methods=['POST'])
def search_courses():
    search_query = request.form.get("search_query")
    if not search_query:
        return jsonify({"error": "Please enter a search query."})

    try:
        courses = get_course_info(search_query)
        return jsonify(courses)
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"})


@app.route('/update_proj', methods=['POST'])
def update_proj():
    user_email = flask_session.get('user_email')
    if not user_email:
        return jsonify({"success": False, "message": "Please log in to update a project."}), 401

    user = session.query(Student).filter_by(email=user_email).first()
    if not user:
        return jsonify({"success": False, "message": "User not found. Please log in again."}), 404

    student_roll = user.roll_no

    try:
        data = request.json
        project_id = data.get('project_id')
        title = data.get('title')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        description = data.get('description', "")

        project = session.query(Projects).filter_by(project_id=project_id, student_id=student_roll).first()

        if not project:
            return jsonify({"success": False, "message": "Project not found."}), 404

        project.title = title
        project.start_date = start_date
        project.end_date = end_date

        # Convert description text (with newlines) to JSON format
        description_points = description.strip().split("\n")
        project.description = json.dumps(description_points)

        session.commit()
        return jsonify({"success": True, "message": "Project updated successfully!"})

    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "message": f"Error updating project: {str(e)}"}), 500

@app.route('/delete_proj', methods=['POST'])
def delete_proj():
    user_email = flask_session.get('user_email')
    if not user_email:
        return jsonify({"success": False, "message": "Please log in to delete a project."}), 401

    user = session.query(Student).filter_by(email=user_email).first()
    if not user:
        return jsonify({"success": False, "message": "User not found. Please log in again."}), 404

    student_roll = user.roll_no

    try:
        data = request.json
        project_id = data.get('project_id')

        project = session.query(Projects).filter_by(project_id=project_id, student_id=student_roll).first()

        if not project:
            return jsonify({"success": False, "message": "Project not found."}), 404

        session.delete(project)
        session.commit()

        return jsonify({"success": True, "message": "Project deleted successfully!"})

    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "message": f"Error deleting project: {str(e)}"}), 500


@app.route('/update_exp', methods=['POST'])
def update_exp():
    user_email = flask_session.get('user_email')
    if not user_email:
        return jsonify({"success": False, "message": "Please log in to update experience."}), 401

    user = session.query(Student).filter_by(email=user_email).first()
    if not user:
        return jsonify({"success": False, "message": "User not found. Please log in again."}), 404

    student_roll = user.roll_no

    try:
        data = request.json
        exp_id = data.get('exp_id')
        company_name = data.get('company_name')
        role = data.get('role')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        description = data.get('description', "")

        experience = session.query(Experience).filter_by(exp_id=exp_id, student_id=student_roll).first()

        if not experience:
            return jsonify({"success": False, "message": "Experience not found."}), 404

        experience.company_name = company_name
        experience.role = role
        experience.start_date = start_date
        experience.end_date = end_date
        experience.description = json.dumps(description.strip().split("\n"))

        session.commit()
        return jsonify({"success": True, "message": "Experience updated successfully!"})

    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "message": f"Error updating experience: {str(e)}"}), 500

@app.route('/delete_exp', methods=['POST'])
def delete_exp():
    user_email = flask_session.get('user_email')
    if not user_email:
        return jsonify({"success": False, "message": "Please log in to delete experience."}), 401

    user = session.query(Student).filter_by(email=user_email).first()
    if not user:
        return jsonify({"success": False, "message": "User not found. Please log in again."}), 404

    student_roll = user.roll_no

    try:
        data = request.json
        exp_id = data.get('exp_id')

        experience = session.query(Experience).filter_by(exp_id=exp_id, student_id=student_roll).first()

        if not experience:
            return jsonify({"success": False, "message": "Experience not found."}), 404

        session.delete(experience)
        session.commit()

        return jsonify({"success": True, "message": "Experience deleted successfully!"})

    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "message": f"Error deleting experience: {str(e)}"}), 500


@app.route('/update_edu', methods=['POST'])
def update_edu():
    user_email = flask_session.get('user_email')
    if not user_email:
        return jsonify({"success": False, "message": "Please log in to update education."}), 401

    user = session.query(Student).filter_by(email=user_email).first()
    if not user:
        return jsonify({"success": False, "message": "User not found. Please log in again."}), 404

    student_roll = user.roll_no

    try:
        data = request.json
        edu_id = data.get('edu_id')
        institution_name = data.get('institution_name')
        degree = data.get('degree')
        field_of_study = data.get('field_of_study')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        cgpa = data.get('cgpa')
        description = data.get('description', "")

        education = session.query(Education).filter_by(edu_id=edu_id, student_id=student_roll).first()

        if not education:
            return jsonify({"success": False, "message": "Education record not found."}), 404

        education.institution_name = institution_name
        education.degree = degree
        education.field_of_study = field_of_study
        education.start_date = start_date
        education.end_date = end_date
        education.cgpa = cgpa
        education.description = json.dumps(description.strip().split("\n"))  # Convert to JSON format

        session.commit()
        return jsonify({"success": True, "message": "Education updated successfully!"})

    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "message": f"Error updating education: {str(e)}"}), 500

@app.route('/delete_edu', methods=['POST'])
def delete_edu():
    user_email = flask_session.get('user_email')
    if not user_email:
        return jsonify({"success": False, "message": "Please log in to delete education."}), 401

    user = session.query(Student).filter_by(email=user_email).first()
    if not user:
        return jsonify({"success": False, "message": "User not found. Please log in again."}), 404

    student_roll = user.roll_no

    try:
        data = request.json
        edu_id = data.get('edu_id')

        education = session.query(Education).filter_by(edu_id=edu_id, student_id=student_roll).first()

        if not education:
            return jsonify({"success": False, "message": "Education record not found."}), 404

        session.delete(education)
        session.commit()

        return jsonify({"success": True, "message": "Education record deleted successfully!"})

    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "message": f"Error deleting education: {str(e)}"}), 500


@app.route('/upload_resume', methods=['GET', 'POST'])
def upload_resume():
    # Ensure the user is logged in
    user_email = flask_session.get('user_email')  # Assuming session contains the logged-in user's email
    student = session.query(Student).filter_by(email=user_email).first()
    
    # Check if the user already has an uploaded resume
    if student.resume_pdf:
        flash('Resume already exists.', 'info')
        return render_template(
            'upload_resume.html',
            student=student,
            existing_resume=True  # Flag for existing resume
        )

    if request.method == 'POST':
        # Extract the uploaded file
        resume = request.files.get('resume')

        # Validate the uploaded file
        if not resume or resume.filename == '':
            flash('Please select a resume to upload.', 'error')
            return render_template('upload_resume.html', student=student)

        # Save the new resume
        filename = f"{student.roll_no}_resume.pdf"
        file_path = os.path.join(UPLOAD_FOLDER, filename)
        resume.save(file_path)

        # Update the database
        student.resume_pdf = filename
        session.commit()

        flash('Resume uploaded successfully!', 'success')
        return render_template('upload_resume.html', student=student, existing_resume=True)  # Set flag after upload

    return render_template('upload_resume.html', student=student)

@app.route('/reviewresume', methods=['GET'])
def reviewresume():
    try:
        # Get the logged-in user's email
        user_email = flask_session.get('user_email')
        if not user_email:
            return redirect(url_for('login'))  # Redirect to login if email is missing

        # Fetch the student record
        student = session.query(Student).filter_by(email=user_email).first()
        if not student:
            return redirect(url_for('homepage'))  # Redirect if student doesn't exist
        
        # Extract the filename
        pdf_filename = os.path.basename(student.resume_pdf) if student.resume_pdf else None
        
        # Pass the student object and PDF filename to the template
        return render_template('reviewresume.html', student=student, resume_pdf_filename=pdf_filename)

    except Exception as e:
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for('homepage'))

@app.route("/updateresume", methods=["GET", "POST"])
def updateresume():
    try:
        # Get the logged-in user's email
        user_email = flask_session.get("user_email")
        if not user_email:
            return redirect(url_for("login"))  # Redirect if not logged in

        # Fetch the student record
        student = session.query(Student).filter_by(email=user_email).first()
        if not student:
            return redirect(url_for("homepage"))  # Redirect if student doesn't exist

        # Construct the resume filename
        resume_filename = f"{student.roll_no}_resume.pdf"
        resume_path = os.path.join(app.config["UPLOAD_FOLDER"], resume_filename) 
        resume_exists = os.path.exists(resume_path)

        # ✅ If no resume is found, redirect to the upload page
        if not resume_exists:
            return redirect(url_for("upload_resume"))

        if request.method == "POST":
            if "resume" in request.files:
                file = request.files["resume"]
                if file.filename.endswith(".pdf"):
                    file.save(resume_path)  # Overwrite existing resume
                    flash("Resume updated successfully!", "success")
                    return redirect(url_for("updateresume"))

        return render_template("update.html", 
                               student_roll_no=student.roll_no,  
                               resume_exists=resume_exists, 
                               resume_filename=resume_filename)

    except Exception as e:
        flash(f"An error occurred: {str(e)}", "error")
        return redirect(url_for("homepage"))


@app.route('/seeexamples')
def seeexamples():
    return render_template('seeexamples.html')


@app.route('/selecttemp')
def selecttemp():
    return render_template('selecttemp.html')

@app.route('/template1')
def template1():
    # Check if the user is logged in
    if 'user_email' not in flask_session:
        flash('Please log in to access this page.', 'danger')
        return redirect(url_for('login'))

    user_email = flask_session['user_email']
    
    # Fetch the logged-in user's student details
    student = session.query(Student).filter_by(email=user_email).first()
    if not student:
        flash('No student record found for the logged-in user.', 'danger')
        return redirect(url_for('homepage'))
    
    # Use session.no_autoflush to prevent accidental updates
    with session.no_autoflush:
        # Fetch student's projects, experience, and education details
        projects = session.query(Projects).filter(Projects.project_id.like(f"{student.roll_no}_%")).all()
        for project in projects:
            project.description = json.loads(project.description)  # Convert string to list

        # Fetch student's experiences
        experiences = session.query(Experience).filter(Experience.exp_id.like(f"{student.roll_no}_%")).all()
        for experience in experiences:
            experience.description = json.loads(experience.description)  # Convert string to list

        # Fetch student's educations
        educations = session.query(Education).filter(Education.edu_id.like(f"{student.roll_no}_%")).all()

    return render_template('template1.html', student=student, projects=projects, experiences=experiences, educations=educations)


@app.route('/update_<section_type>/<string:item_id>', methods=['POST'])
def update_section(section_type, item_id):
    if 'user_email' not in flask_session:
        return jsonify({'message': 'You are not logged in'}), 401

    try:
        data = request.get_json()
        student = session.query(Student).filter_by(email=flask_session['user_email']).first()

        # Map section types to correct table names and primary key fields
        model_map = {
            "experience": {"model": Experience, "id_field": "exp_id"},
            "project": {"model": Projects, "id_field": "project_id"},
            "education": {"model": Education, "id_field": "edu_id"}
        }

        # Ensure the section type is valid
        if section_type not in model_map:
            return jsonify({'message': 'Invalid section type'}), 400

        # Query the correct table using the correct ID field
        model = model_map[section_type]["model"]
        id_field = model_map[section_type]["id_field"]

        item = session.query(model).filter_by(**{id_field: item_id, "student_id": student.roll_no}).first()

        if not item:
            return jsonify({'message': f'{section_type} not found'}), 404

        for key, value in data.items():
            if key == "description":  # Convert description list to JSON
                setattr(item, key, json.dumps(value))
            else:
                setattr(item, key, value)

        session.commit()
        return jsonify(data), 200

    except Exception as e:
        session.rollback()
        return jsonify({'message': f'Error updating {section_type}: {str(e)}'}), 500

@app.route('/delete_<section_type>/<string:item_id>', methods=['DELETE'])
def delete_section(section_type, item_id):
    if 'user_email' not in flask_session:
        return jsonify({'message': 'You are not logged in'}), 401

    try:
        student = session.query(Student).filter_by(email=flask_session['user_email']).first()

        # Map section types to correct table names and primary key fields
        model_map = {
            "experience": {"model": Experience, "id_field": "exp_id"},
            "project": {"model": Projects, "id_field": "project_id"},
            "education": {"model": Education, "id_field": "edu_id"}
        }

        # Ensure the section type is valid
        if section_type not in model_map:
            return jsonify({'message': 'Invalid section type'}), 400

        # Query the correct table using the correct ID field
        model = model_map[section_type]["model"]
        id_field = model_map[section_type]["id_field"]

        item = session.query(model).filter_by(**{id_field: item_id, "student_id": student.roll_no}).first()

        if not item:
            return jsonify({'message': f'{section_type} not found'}), 404

        session.delete(item)
        session.commit()
        return jsonify({'message': f'{section_type.capitalize()} deleted successfully!'}), 200

    except Exception as e:
        session.rollback()
        return jsonify({'message': f'Error deleting {section_type}: {str(e)}'}), 500

@app.route('/get_student_id', methods=['GET'])
def get_student_id():
    # Check if the user is logged in
    if 'user_email' not in flask_session:
        flash('Please log in to access this page.', 'danger')
        return redirect(url_for('login'))

    user_email = flask_session['user_email']
    
    # Fetch the logged-in user's student details
    student = session.query(Student).filter_by(email=user_email).first()
    if not student:
        flash('No student record found for the logged-in user.', 'danger')
        return redirect(url_for('homepage'))

    # Assuming user is logged in and session holds student_id
    student_id = student.roll_no

    if not student_id:
        return jsonify({"error": "Student ID not found"}), 401  # Unauthorized

    return jsonify({"student_id": student_id})

@app.route('/add_projects', methods=['POST'])
def add_projects():
    data = request.get_json()
    required_fields = ["title", "start_date", "end_date", "description", "student_id"]
    
    # Check for missing fields
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify({"error": f"Missing required fields: {missing_fields}"}), 400

    # Ensure description is a valid list
    if not isinstance(data.get("description", []), list):
        return jsonify({"error": "Description must be a list"}), 400

    # Convert description list to JSON string
    description_str = json.dumps(data["description"])

    # Generate a unique `project_id`
    student_id = data["student_id"]
    existing_project_count = session.query(Projects).filter_by(student_id=student_id).count()
    new_project_id = f"{student_id}_P{existing_project_count + 1}"

    new_project = Projects(
        project_id=new_project_id,
        title=data["title"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        description=description_str,
        student_id=student_id
    )

    try:
        session.add(new_project)
        session.commit()
        return jsonify({"message": "Project added successfully", "project_id": new_project.project_id}), 201

    except Exception as e:
        session.rollback()  # Prevent database corruption
        return jsonify({"error": "Internal Server Error"}), 500
    
# Route to add a new Education entry
@app.route('/add_education', methods=['POST'])
def add_education():
    data = request.get_json()

    required_fields = ["institution_name", "degree", "field_of_study", "start_date", "end_date", "cgpa", "student_id"]
    
    # Check for missing fields
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify({"error": f"Missing required fields: {missing_fields}"}), 400

    # Generate a unique `education_id`
    student_id = data["student_id"]
    existing_education_count = session.query(Education).filter_by(student_id=student_id).count()
    new_education_id = f"{student_id}_ED{existing_education_count + 1}"

    new_education = Education(
        edu_id=new_education_id,
        institution_name=data["institution_name"],
        degree=data["degree"],
        field_of_study=data["field_of_study"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        cgpa=data["cgpa"],
        student_id=student_id
    )

    try:
        session.add(new_education)
        session.commit()
        return jsonify({"message": "Education added successfully", "edu_id": new_education.edu_id}), 201

    except Exception as e:
        session.rollback()  # Prevent database corruption
        return jsonify({"error": "Internal Server Error"}), 500

@app.route('/add_experiences', methods=['POST'])
def add_experiences():
    data = request.get_json()
    required_fields = ["role", "company_name", "start_date", "end_date", "description", "student_id"]
    
    # Check for missing fields
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify({"error": f"Missing required fields: {missing_fields}"}), 400

    # Ensure description is a valid list
    if not isinstance(data.get("description", []), list):
        return jsonify({"error": "Description must be a list"}), 400

    # Convert description list to JSON string
    description_str = json.dumps(data["description"])

    # Generate a unique `experience_id`
    student_id = data["student_id"]
    existing_experience_count = session.query(Experience).filter_by(student_id=student_id).count()
    new_experience_id = f"{student_id}_E{existing_experience_count + 1}"

    new_experience = Experience(
        exp_id=new_experience_id,
        role=data["role"],
        company_name=data["company_name"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        description=description_str,
        student_id=student_id
    )

    try:
        session.add(new_experience)
        session.commit()
        return jsonify({"message": "Experience added successfully", "exp_id": new_experience.exp_id}), 201

    except Exception as e:
        session.rollback()  # Prevent database corruption
        return jsonify({"error": "Internal Server Error"}), 500


@app.route('/template2')
def template2():
    # Check if the user is logged in
    if 'user_email' not in flask_session:
        flash('Please log in to access this page.', 'danger')
        return redirect(url_for('login'))

    user_email = flask_session['user_email']
    
    # Fetch the logged-in user's student details
    student = session.query(Student).filter_by(email=user_email).first()
    if not student:
        flash('No student record found for the logged-in user.', 'danger')
        return redirect(url_for('homepage'))
    
    # Fetch existing skills for the student
    skill_ids = [int(skill_id) for skill_id in student.skills.split('+')] if student.skills else []
    skills = session.query(Skills).filter(Skills.skill_id.in_(skill_ids)).all()
    skill_data = [{'skill_id': skill.skill_id, 'skill_name': skill.skill_name} for skill in skills]

    # Fetch all available skills from the database (optional for dropdown)
    all_skills = session.query(Skills).all()
    all_skill_data = [{'id': s.skill_id, 'name': s.skill_name} for s in all_skills]

    # Helper function to convert date format
    def convert_date_format(date_str):
        if not date_str:
            return None
        try:
            date_obj = datetime.strptime(date_str, "%B, %Y")  # Example: "July, 2024"
            return date_obj.strftime("%Y-%m")  # Convert to "2024,07"
        except ValueError:
            return date_str  # Return original if parsing fails

    # Use session.no_autoflush to prevent accidental updates
    with session.no_autoflush:
        # Fetch student's projects, experience, and education details
        projects = session.query(Projects).filter(Projects.project_id.like(f"{student.roll_no}_%")).all()
        for project in projects:
            project.description = json.loads(project.description)  # Convert string to list
            project.start_date = convert_date_format(project.start_date)
            project.end_date = convert_date_format(project.end_date)

        # Fetch student's experiences
        experiences = session.query(Experience).filter(Experience.exp_id.like(f"{student.roll_no}_%")).all()
        for experience in experiences:
            experience.description = json.loads(experience.description)  # Convert string to list
            experience.start_date = convert_date_format(experience.start_date)
            experience.end_date = convert_date_format(experience.end_date)

        # Fetch student's educations
        educations = session.query(Education).filter(Education.edu_id.like(f"{student.roll_no}_%")).all()
        for education in educations:
            if education.description:
                try:
                    education.description = json.loads(education.description)  # Convert JSON string to list
                except json.JSONDecodeError:
                    education.description = []  # Fallback if decoding fails
            education.start_date = convert_date_format(education.start_date)
            education.end_date = convert_date_format(education.end_date)

    return render_template(
        'template2.html',
        student=student,
        projects=projects,
        experiences=experiences,
        educations=educations,
        skills=skill_data,  # Send user's skills to template
        all_skill_data=all_skill_data  # Send all available skills for dropdown
    )


@app.route('/add_education2', methods=['POST'])
def add_education2():
    data = request.get_json()

    required_fields = ["institution_name", "degree", "field_of_study", "start_date", "end_date", "student_id"]
    
    # Check for missing fields
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify({"error": f"Missing required fields: {missing_fields}"}), 400
# Ensure description is a valid list if provided
    description = data.get("description", [])
    if description and not isinstance(description, list):
        return jsonify({"error": "Description must be a list"}), 400

    # Convert description list to JSON string
    description_str = json.dumps(description) if description else None

    # Generate a unique `education_id`
    student_id = data["student_id"]
    existing_education_count = session.query(Education).filter_by(student_id=student_id).count()
    new_education_id = f"{student_id}_ED{existing_education_count + 1}"

    new_education = Education(
        edu_id=new_education_id,
        institution_name=data["institution_name"],
        degree=data["degree"],
        field_of_study=data["field_of_study"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        description=description_str,  # Store as JSON string
        student_id=student_id
    )

    try:
        session.add(new_education)
        session.commit()
        return jsonify({"message": "Education added successfully", "edu_id": new_education.edu_id}), 201

    except Exception as e:
        session.rollback()  # Prevent database corruption
        return jsonify({"error": "Internal Server Error"}), 500


@app.route('/template3')
def template3():
    # Check if the user is logged in
    if 'user_email' not in flask_session:
        flash('Please log in to access this page.', 'danger')
        return redirect(url_for('login'))

    user_email = flask_session['user_email']
    
    # Fetch the logged-in user's student details
    student = session.query(Student).filter_by(email=user_email).first()
    if not student:
        flash('No student record found for the logged-in user.', 'danger')
        return redirect(url_for('homepage'))
    
    # Fetch existing skills for the student
    skill_ids = [int(skill_id) for skill_id in student.skills.split('+')] if student.skills else []
    skills = session.query(Skills).filter(Skills.skill_id.in_(skill_ids)).all()
    skill_data = [{'skill_id': skill.skill_id, 'skill_name': skill.skill_name} for skill in skills]

    # Fetch all available skills from the database (optional for dropdown)
    all_skills = session.query(Skills).all()
    all_skill_data = [{'id': s.skill_id, 'name': s.skill_name} for s in all_skills]

    # Use session.no_autoflush to prevent accidental updates
    with session.no_autoflush:
        # Fetch student's projects, experience, and education details
        projects = session.query(Projects).filter(Projects.project_id.like(f"{student.roll_no}_%")).all()
        for project in projects:
            project.description = json.loads(project.description)  # Convert string to list
            project.start_date = project.start_date
            project.end_date = project.end_date

        # Fetch student's experiences
        experiences = session.query(Experience).filter(Experience.exp_id.like(f"{student.roll_no}_%")).all()
        for experience in experiences:
            experience.description = json.loads(experience.description)  # Convert string to list
            experience.start_date = experience.start_date
            experience.end_date = experience.end_date

        # Fetch student's educations
        educations = session.query(Education).filter(Education.edu_id.like(f"{student.roll_no}_%")).all()
        for education in educations:
            if education.description:
                try:
                    education.description = json.loads(education.description)  # Convert JSON string to list
                except json.JSONDecodeError:
                    education.description = []  # Fallback if decoding fails
            else:
                education.description = []  # Handle missing or empty description
            education.start_date = education.start_date
            education.end_date = education.end_date

    stored_languages = student.language.split('+') if student.language else []

    print("Languages :", stored_languages)
    return render_template(
        'template3.html',
        student=student,
        projects=projects,
        experiences=experiences,
        educations=educations,
        skills=skill_data,  # Send user's skills to template
        all_skill_data=all_skill_data, # Send all available skills for dropdown
        stored_languages=stored_languages
    )

# Route to add a new Education entry
@app.route('/add_education3', methods=['POST'])
def add_education3():
    data = request.get_json()

    required_fields = ["institution_name", "degree", "field_of_study", "start_date", "end_date", "cgpa", "student_id"]
    
    # Check for missing fields
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return jsonify({"error": f"Missing required fields: {missing_fields}"}), 400

    # Generate a unique `education_id`
    student_id = data["student_id"]
    # Fetch existing edu_ids like '2216415_ED1', '2216415_ED2', etc.
    existing_ids = session.query(Education.edu_id).filter(Education.student_id == student_id).all()
    existing_nums = [
        int(edu_id[0].split('_ED')[-1])
        for edu_id in existing_ids
        if '_ED' in edu_id[0]
    ]

    next_num = max(existing_nums) + 1 if existing_nums else 1
    new_education_id = f"{student_id}_ED{next_num}"

    description = json.dumps(data.get("description", []))

    new_education = Education(
        edu_id=new_education_id,
        institution_name=data["institution_name"],
        degree=data["degree"],
        field_of_study=data["field_of_study"],
        start_date=data["start_date"],
        end_date=data["end_date"],
        cgpa=data["cgpa"],
        student_id=student_id,
        description=description
    )

    try:
        session.add(new_education)
        session.commit()
        return jsonify({"message": "Education added successfully", "edu_id": new_education.edu_id}), 201

    except Exception as e:
        session.rollback()  # Prevent database corruption
        return jsonify({"error": str(e)}), 500

@app.route('/add_skill', methods=['POST'])
def add_skill():
    try:
        data = request.json  # Get data from the frontend
        skill_name = data.get("skill_name", "").strip()

        if not skill_name:
            return jsonify({"error": "Skill name is required"}), 400

        # Check if the skill already exists
        existing_skill = session.query(Skills).filter_by(skill_name=skill_name).first()

        if existing_skill:
            return jsonify({"message": "Skill already exists", "is_new": False}), 200


        return jsonify({"message": "Skill added successfully", "is_new": True}), 200

    except Exception as e:
        print("Database error:", str(e))
        return jsonify({"error": "Database error"}), 500

@app.route('/add_language', methods=['POST'])
def add_language():
    """Adds a new language to the student's profile."""

    if 'user_email' not in flask_session:
        print("❌ Error: User not logged in")
        return jsonify({"error": "User not logged in"}), 401

    user_email = flask_session['user_email']
    student = session.query(Student).filter_by(email=user_email).first()

    if not student:
        print(f"❌ No student record found for email: {user_email}")  
        return jsonify({"error": "Student record not found"}), 404

    try:
        data = request.json
        print(f"📨 Received Data: {data}")  # ✅ Debugging incoming data
        new_language = data.get('language_name')

        if not new_language:
            print("❌ Error: Invalid language input")
            return jsonify({"error": "Invalid language input"}), 400

        existing_languages = student.language.split('+') if student.language else []
        existing_languages = [lang.strip() for lang in existing_languages if lang]

        if new_language in existing_languages:
            print(f"⚠️ Language '{new_language}' already exists.")
            return jsonify({"message": "Language already exists"}), 200

        existing_languages.append(new_language)
        student.language = '+'.join(existing_languages)

        session.add(student)
        session.flush()
        session.commit()

        print(f"🆕 Updated languages for {user_email}: {existing_languages}")  
        return jsonify({"message": "Language added successfully!"})

    except Exception as e:
        session.rollback()
        print(f"❌ Error updating languages: {e}")  
        return jsonify({"error": "Internal Server Error"}), 500

@app.route("/delete_language", methods=["POST"])
def delete_language():
    try:
        if 'user_email' not in flask_session:
            return jsonify({"success": False, "error": "User not logged in"}), 401

        user_email = flask_session['user_email']
        data = request.json
        language_name = data.get("language")

        if not language_name:
            return jsonify({"success": False, "error": "No language provided"}), 400

        # ✅ Fetch student record
        student = session.query(Student).filter_by(email=user_email).first()

        if not student or not student.language:
            return jsonify({"success": False, "error": "Student or language data not found"}), 404

        # ✅ Convert stored languages string to list
        existing_languages = student.language.split('+')

        # ✅ Remove the selected language
        if language_name in existing_languages:
            existing_languages.remove(language_name)
            student.language = '+'.join(existing_languages)  # Convert back to string
            session.commit()
            return jsonify({"success": True}), 200
        else:
            return jsonify({"success": False, "error": "Language not found"}), 404

    except Exception as e:
        session.rollback()
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/template4')
def template4():
    # Check if the user is logged in
    if 'user_email' not in flask_session:
        flash('Please log in to access this page.', 'danger')
        return redirect(url_for('login'))

    user_email = flask_session['user_email']
    
    # Fetch the logged-in user's student details
    student = session.query(Student).filter_by(email=user_email).first()
    if not student:
        flash('No student record found for the logged-in user.', 'danger')
        return redirect(url_for('homepage'))
    
    # Fetch existing skills for the student
    skill_ids = [int(skill_id) for skill_id in student.skills.split('+')] if student.skills else []
    skills = session.query(Skills).filter(Skills.skill_id.in_(skill_ids)).all()
    skill_data = [{'skill_id': skill.skill_id, 'skill_name': skill.skill_name} for skill in skills]

    # Fetch all available skills from the database (optional for dropdown)
    all_skills = session.query(Skills).all()
    all_skill_data = [{'id': s.skill_id, 'name': s.skill_name} for s in all_skills]


    # Use session.no_autoflush to prevent accidental updates
    with session.no_autoflush:
        # Fetch student's projects, experience, and education details
        projects = session.query(Projects).filter(Projects.project_id.like(f"{student.roll_no}_%")).all()
        for project in projects:
            project.description = json.loads(project.description)  # Convert string to list

        # Fetch student's experiences
        experiences = session.query(Experience).filter(Experience.exp_id.like(f"{student.roll_no}_%")).all()
        for experience in experiences:
            experience.description = json.loads(experience.description)  # Convert string to list

        # Fetch student's educations
        educations = session.query(Education).filter(Education.edu_id.like(f"{student.roll_no}_%")).all()

    return render_template('template4.html', student=student, projects=projects, experiences=experiences, educations=educations, skills=skill_data, all_skill_data=all_skill_data)


#STAFF ROUTES.............
@app.route('/homestaff')
@nocache
def homestaff():
    return render_template('homestaff.html')

@app.route('/staffprofile', methods=['GET', 'POST'])
def staffprofile():
    if request.method == 'POST':
        try:
            # Collect form data
            staff_id = request.form['employee_id']  
            staff_name = request.form['name'] 
            email_bv = request.form['email']  

            # Insert data into the Staff table
            new_staff = Staff(
                staff_id=staff_id,
                staff_name=staff_name,
                email_bv=email_bv
            )
            session.add(new_staff)

            # Update first login status for user
            user = session.query(Login).filter_by(email=email_bv).first()
            if user:
                user.first_login = False
            session.commit()

            return redirect(url_for('homestaff')) 
        except Exception as e:
            session.rollback()
            flash(f"An error occurred: {e}", 'error')
            return redirect(url_for('staffprofile'))

    return render_template('staffprofile.html')

@app.route('/staffaccount')
@nocache
def staffaccount():
    user_email = flask_session.get('user_email') 
    staff_member = session.query(Staff).filter_by(email_bv=user_email).first()

    if not staff_member:
        flash('Staff details not found. Please contact support.', 'error')
        return redirect(url_for('homestaff'))

    return render_template('staffaccount.html', staff=staff_member)

@app.route('/search-student', methods=['GET'])
def search_student():
    skills = session.query(Skills.skill_id, Skills.skill_name).all()
    skills_options = [{'value': skill.skill_id, 'label': skill.skill_name} for skill in skills]

    search_by = []
    filters = {}

    # Sorting
    sort_by = request.args.get('sort_by', 'roll_no')
    order = request.args.get('order', 'asc')
    sort_order = asc if order == 'asc' else desc

    # Get input values (typed or selected)
    cgpa = request.args.get('cgpa')
    branch = request.args.get('branch')
    skill_input = request.args.get('skills')  # This should be a skill ID from the dropdown
    section = request.args.get('section')
    batch = request.args.get('batch')

    # If no filters are provided, return an empty page
    if not any([cgpa, branch, skill_input, section, batch]):
        return render_template('searchstudent.html', students=[], skills_options=skills_options)

    # Validate CGPA
    if cgpa:
        try:
            filters['cgpa'] = float(cgpa)
            search_by.append(f"CGPA: {filters['cgpa']}")
        except ValueError:
            return render_template('searchstudent.html', error="Invalid CGPA value.", students=[], skills_options=skills_options)

    # Validate Skills (ensure input is a valid skill ID)
    skill_id = None
    if skill_input:
        try:
            skill_id = int(skill_input)  # Convert skill ID from dropdown
            filters['skills'] = skill_id
            skill_name = session.query(Skills.skill_name).filter_by(skill_id=skill_id).scalar()
            search_by.append(f"Skill: {skill_name}")
        except ValueError:
            return render_template('searchstudent.html', error="Invalid skill selected.", students=[], skills_options=skills_options)

    # Validate other fields
    if branch:
        filters['branch'] = branch
        search_by.append(f"Branch: {filters['branch']}")
    if section:
        filters['section'] = section
        search_by.append(f"Section: {filters['section']}")
    if batch:
        try:
            filters['batch'] = int(batch)
            search_by.append(f"Batch: {filters['batch']}")
        except ValueError:
            return render_template('searchstudent.html', error="Invalid batch value.", students=[], skills_options=skills_options)

    search_by = ", ".join(search_by) if search_by else None

    # Query the database
    query = session.query(Student)

    if 'cgpa' in filters:
        query = query.filter(Student.cgpa >= filters['cgpa'])
    if 'branch' in filters:
        query = query.filter(Student.branch == filters['branch'])
    if 'section' in filters:
        query = query.filter(Student.section == filters['section'])
    if 'batch' in filters:
        query = query.filter(Student.batch == filters['batch'])

    # Skill Filtering (Ensure it works with StudentSkills table)
    if skill_id:
        query = query.join(StudentSkills, Student.roll_no == StudentSkills.student_id).filter(StudentSkills.skill_id == skill_id)

    # Ensure sort_by is a valid column
    valid_sort_columns = ['roll_no', 'ID', 'name', 'program', 'phone_no', 'email', 'cgpa', 'branch', 'section', 'batch']
    if sort_by not in valid_sort_columns:
        sort_by = 'roll_no'  # Default to roll_no if invalid

    query = query.order_by(sort_order(getattr(Student, sort_by)))
    students = query.all()

    # Efficiently Fetch Student Skills in One Query
    student_data = []
    student_ids = [student.roll_no for student in students]
    
    if student_ids:
        student_skills = (
            session.query(StudentSkills.student_id, Skills.skill_name)
            .join(Skills, Skills.skill_id == StudentSkills.skill_id)
            .filter(StudentSkills.student_id.in_(student_ids))
            .all()
        )

        # Map student skills
        skills_map = {}
        for student_id, skill_name in student_skills:
            if student_id not in skills_map:
                skills_map[student_id] = []
            skills_map[student_id].append(skill_name)

    # Format student data
    for student in students:
        student_data.append({
            'roll_no': student.roll_no,
            'ID': student.ID,
            'name': student.name,
            'program': student.program,
            'phone_no': student.phone_no,
            'email': student.email,
            'cgpa': student.cgpa,
            'branch': student.branch,
            'skills': ', '.join(skills_map.get(student.roll_no, [])),  # Get skills from the map
            'section': student.section,
            'batch': student.batch,
        })

    return render_template('searchstudent.html', students=student_data, search_by=search_by, skills_options=skills_options, sort_by=sort_by, order=order)

@app.route('/download_searched_csv', methods=['GET'])
def download_searched_csv():
    cgpa = request.args.get('cgpa')
    branch = request.args.get('branch')
    skills = request.args.get('skills')
    section = request.args.get('section')
    batch = request.args.get('batch')
    sort_by = request.args.get('sort_by', 'roll_no')
    order = request.args.get('order', 'asc')

    valid_sort_columns = ['roll_no', 'name', 'ID', 'section', 'branch', 'batch', 'cgpa']
    if sort_by not in valid_sort_columns:
        sort_by = 'roll_no'

    sort_order = asc if order == 'asc' else desc

    filters = {}
    if cgpa:
        filters['cgpa'] = float(cgpa)
    if branch:
        filters['branch'] = branch
    if skills:
        filters['skills'] = int(skills)
    if section:
        filters['section'] = section
    if batch:
        filters['batch'] = batch

    query = session.query(Student)

    if 'cgpa' in filters:
        query = query.filter(Student.cgpa >= filters['cgpa'])
    if 'branch' in filters:
        query = query.filter(Student.branch == filters['branch'])
    if 'section' in filters:
        query = query.filter(Student.section == filters['section'])
    if 'batch' in filters:
        query = query.filter(Student.batch == filters['batch'])
    if 'skills' in filters:
        query = query.join(StudentSkills).filter(StudentSkills.skill_id == filters['skills'])

    query = query.order_by(sort_order(getattr(Student, sort_by)))
    students = query.all()

    base_url = "http://127.0.0.1:5000/uploads/"

    # Create an Excel Workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Searched Students"

    # Get all column names from the Student table
    student_columns = [
        "roll_no", "enrolment_no", "first_name", "middle_name", "last_name", "name", "ID", "program", "section",
        "branch", "batch", "phone_no", "whatsapp_no", "personal_email", "email", "parents_contact", "landline_no",
        "father_name", "mother_name", "dob", "address", "district", "state", "pin_code", "aadhar_number", "pan_number",
        "passport_number", "language", "x_total_marks", "x_marks_obtained", "x_percentage", "x_year_of_passing",
        "x_board", "xii_total_marks", "xii_marks_obtained", "xii_percentage", "xii_year_of_passing", "xii_board",
        "cgpa", "sgpa_1", "sgpa_2", "sgpa_3", "sgpa_4", "sgpa_5", "sgpa_6", "sgpa_7", "sgpa_8",
        "two_months_internship", "two_months_internship_company", "two_months_internship_stipend", "six_months_internship",
        "six_months_internship_company", "six_months_internship_stipend", "full_time_placement",
        "full_time_placement_company", "full_time_placement_package", "resume_pdf", "aadhar_card", "result_10th",
        "result_12th", "latest_sem_marksheet"
    ]

    # Add Headers
    ws.append(student_columns)

    # Apply bold font to headers
    for cell in ws[1]:
        cell.font = Font(bold=True)

    # Function to format document links
    def file_url_or_text(roll_no, file_type, base_url):
        file_name = f"{roll_no}_{file_type}.pdf"
        file_path = os.path.abspath(os.path.join("uploads", file_name))
        if os.path.exists(file_path):
            return f'=HYPERLINK("{base_url}{file_name}", "{file_name}")'
        return "No File"


    # Populate Student Data
    for index, student in enumerate(students, start=2):
        row_data = []
        for col in student_columns:
            value = getattr(student, col, "")

            # Convert boolean values to "Yes"/"No"
            if isinstance(value, bool):
                value = "Yes" if value else "No"

            if col == "resume_pdf":
                value = file_url_or_text(student.roll_no, "resume", base_url)
            elif col == "aadhar_card":
                value = file_url_or_text(student.roll_no, "aadhar_card", base_url)
            elif col == "result_10th":
                value = file_url_or_text(student.roll_no, "10th_result", base_url)
            elif col == "result_12th":
                value = file_url_or_text(student.roll_no, "12th_result", base_url)
            elif col == "latest_sem_marksheet":
                value = file_url_or_text(student.roll_no, "latest_sem_marksheet", base_url)

            row_data.append(value if value is not None else "")

        ws.append(row_data)

        # Adjust row height
        ws.row_dimensions[index].height = 12  # Default height

    # Auto-adjust column widths
    for col_num, col_cells in enumerate(ws.columns, 1):
        max_length = 0
        col_letter = get_column_letter(col_num)
        for cell in col_cells:
            if cell.value:
                if isinstance(cell.value, str) and cell.value.startswith('=HYPERLINK'):
                    # Extracting the visible text inside the HYPERLINK formula
                    visible_text = cell.value.split('", "')[-1].strip('")')
                    max_length = max(max_length, len(visible_text))
                else:
                    max_length = max(max_length, len(str(cell.value)))
        adjusted_width = max_length + 2  # Adding some padding
        ws.column_dimensions[col_letter].width = adjusted_width
        
    # Save Excel File to BytesIO Buffer
    output = BytesIO()
    wb.save(output)
    output.seek(0)

    return send_file(
        output,
        download_name="searched_students.xlsx",
        as_attachment=True,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

@app.route('/view_resume', methods=['GET'])
def view_resume():
    # Get search criteria from the query parameters
    roll_no = request.args.get('roll_no')
    student_id = request.args.get('ID')

    # If no search criteria are provided, just render the page without results
    if not roll_no and not student_id:
        return render_template('view_resume.html', resume_link=None, student_name=None, error=None)

    filters = {}

    # Add filters based on the user's search input
    if roll_no:
        if roll_no.isdigit():
            filters['roll_no'] = roll_no
        else:
            return render_template('view_resume.html', resume_link=None, student_name=None, error="Invalid Roll Number. Please enter a valid number.")
    if student_id:
        filters['ID'] = student_id

    query = session.query(Student)

    if 'roll_no' in filters:
        query = query.filter(Student.roll_no == filters['roll_no'])
    if 'ID' in filters:
        query = query.filter(Student.ID == filters['ID'])

    student = query.first()  # Get the first matching student

    if not student:
        return render_template('view_resume.html', resume_link=None, student_name=None, error="No student found with the given criteria.")

    # Generate the resume PDF link
    resume_pdf_filename = f"{student.roll_no}_resume.pdf"
    resume_link = url_for('uploaded_file', filename=resume_pdf_filename)

    return render_template('view_resume.html', resume_link=resume_link, student_name=student.name, error=None)

def get_sender_credentials():
    email_entry = session.query(SystemConfig).filter_by(config_name="sender_email").first()
    password_entry = session.query(SystemConfig).filter_by(config_name="sender_password").first()

    sender_email = email_entry.config_value if email_entry else Config.MAIL_USERNAME
    sender_password = password_entry.config_value if password_entry else Config.MAIL_PASSWORD

    app.config.update(
        MAIL_USERNAME=sender_email,
        MAIL_PASSWORD=sender_password
    )

    # Reinitialize Flask-Mail to ensure changes take effect
    global mail
    mail = Mail(app)  


    return sender_email, sender_password

def send_mail_with_attachments(to_email, subject, message_body, attachments):
    """Send an email using the configured sender email."""
    sender_email, sender_password = get_sender_credentials()
    msg = Message(
        subject=subject,
        recipients=[to_email],
        body=message_body,
        sender=sender_email
    )
    
    if attachments:
        for attachment in attachments:

            if hasattr(attachment, 'filename') and allowed_file(attachment.filename):
                try:
                    attachment.stream.seek(0)  # Reset file pointer
                    attachment_data = attachment.read()

                    if attachment_data:
                        # Secure the filename and attach it
                        msg.attach(
                            secure_filename(attachment.filename),  # Secure the filename
                            attachment.content_type or 'application/octet-stream',  # MIME type
                            attachment_data
                        )
                    else:
                        print(f"Attachment {attachment.filename} is empty.")
                except Exception as e:
                    print(f"Error while attaching {attachment.filename}: {e}")
            else:
                print(f"Invalid or unsupported file type: {attachment.filename}")

    try:
        mail.send(msg)
    except Exception as e:
        raise Exception(f"Failed to send email: {e}")
    
@app.route('/sendmails', methods=['GET', 'POST'])
def sendmails():
    if request.method == 'GET':
        # Retrieve filtering criteria from GET request
        branch = request.args.get('branch')
        section = request.args.get('section')
        batch = request.args.get('batch')

        # Check if any filtering criteria are provided
        if not branch and not section and not batch:
            students = []  # No students by default
        else:
            # Initialize a query to filter students
            query = session.query(Student)
            if branch:
                query = query.filter(Student.branch == branch)
            if section:
                query = query.filter(Student.section == section)
            if batch:
                query = query.filter(Student.batch == batch)

            # Fetch the filtered students
            students = query.all()

        # Render the page with the filtered students
        return render_template('sendmails.html', students=students, message=None)

    elif request.method == 'POST':
        # Retrieve the email subject and message
        subject = request.form['subject']
        message = request.form['message']
        attachments = request.files.getlist('attachments')

        to_emails = request.form.get('to', '').split(', ')
        # Retrieve filtering criteria from form fields
        branch = request.form.get('branch')
        section = request.form.get('section')
        batch = request.form.get('batch')

        # Initialize a query to filter students based on the criteria
        query = session.query(Student)
        if branch:
            query = query.filter(Student.branch == branch)
        if section:
            query = query.filter(Student.section == section)
        if batch:
            query = query.filter(Student.batch == batch)

        # Fetch the filtered students
        students = query.all()

        try:
            # Send emails
            successful_emails = 0
            failed_emails = []

            for email in to_emails:
                try:
                    send_mail_with_attachments(email.strip(), subject, message, attachments)
                    successful_emails += 1
                except Exception as e:
                    failed_emails.append(email)

            # Feedback message
            success_message = f"Emails sent to {successful_emails} students successfully!"
            if failed_emails:
                success_message += f" Failed to send to {len(failed_emails)} students: {', '.join(failed_emails)}"
        except Exception as e:
            success_message = f"Failed to process emails: {str(e)}"

        # Re-render the page with the result message
        return render_template('sendmails.html', students=students, message=success_message)


#ADMIN ROUTES.......
def initialize_admin_user():
    # Check if the admin user already exists
    existing_admin = session.query(Login).filter_by(email="admin@banasthali.in").first()
    if existing_admin:
        print("")
    else:
        # Create and add the admin user
        admin_user = Login(
            full_name="Admin User",
            email="admin@banasthali.in",
            password=generate_password_hash("Admin123*"),
            first_login=False,
            is_admin=True
        )
        
        session.add(admin_user)
        session.commit()

@app.route('/homeadmin')
@nocache
def homeadmin():
    return render_template('homeadmin.html')

@app.route('/managesystemsettings')
@nocache
def managesystemsettings():
    return render_template('managesystemsettings.html')


@app.route("/configure_sender_email", methods=["GET", "POST"])
@nocache
def configure_sender_email():
    if request.method == "POST":
        new_email = request.form.get("new_email")
        new_password = request.form.get("app_password")

        if new_email and new_password:
            # Update email
            email_config = session.query(SystemConfig).filter_by(config_name="sender_email").first()
            if email_config:
                email_config.config_value = new_email
            else:
                email_config = SystemConfig(config_name="sender_email", config_value=new_email)
                session.add(email_config)

            # Update password
            password_config = session.query(SystemConfig).filter_by(config_name="sender_password").first()
            if password_config:
                password_config.config_value = new_password
            else:
                password_config = SystemConfig(config_name="sender_password", config_value=new_password)
                session.add(password_config)

            session.commit()
            flash("Sender email and password updated successfully!", "success")
        else:
            flash("Please provide a valid email and password.", "error")

        return redirect(url_for("configure_sender_email"))

    # Fetch current sender email for display
    current_email_entry = session.query(SystemConfig).filter_by(config_name="sender_email").first()
    current_email = current_email_entry.config_value if current_email_entry else "praavinya.ai@gmail.com"

    return render_template("configure_sender_email.html", current_email=current_email)

@app.route('/managestaff')
@nocache
def manage_staff():
    session.rollback()
    return render_template('manage_staff.html')

@app.route('/add-staff', methods=['POST'])
@nocache
def add_staff():
    staff_id = request.form['staff_id']  # Get manually entered Staff ID
    staff_name = request.form['staff_name']
    email_bv = request.form['email_bv']
    password = request.form['password']

    # Validate email domain
    if not email_bv.endswith("@banasthali.in"):
        flash("Invalid email. Staff email must end with '@banasthali.in'.", "danger")
        return redirect('/managestaff')

    # Check if staff_id or email already exists
    existing_staff = session.query(Staff).filter(Staff.staff_id == staff_id).first()
    existing_login = session.query(Login).filter(Login.email == email_bv).first()

    if existing_staff:
        flash("Staff ID already exists. Please enter a unique Staff ID.", "danger")
        return redirect('/managestaff')

    if existing_login:
        flash("Email already exists. Please use a different email.", "danger")
        return redirect('/managestaff')

    # Hash the password
    hashed_password = generate_password_hash(password)

    try:
        # Create new staff and login entries
        new_login = Login(
            full_name=staff_name,
            email=email_bv,
            password=hashed_password,
            first_login=True
        )

        new_staff = Staff(
            staff_id=staff_id,  # Use the manually entered ID
            staff_name=staff_name,
            email_bv=email_bv
        )

        # Add both to the session and commit together
        session.add(new_login)
        session.add(new_staff)
        session.commit()

        flash("Staff member added successfully.", "success")
    except IntegrityError:
        session.rollback()
        flash("Error: Staff ID or email already exists in the database.", "danger")
    except Exception as e:
        session.rollback()
        flash(f"Error adding staff: {str(e)}", "danger")

    return redirect(url_for('manage_staff'))  # Redirect using url_for

@app.route('/view-staff')
@nocache
def view_staff():
    staff_members = session.query(Staff).all()  # Fetch all staff members from the database
    return render_template('viewstaff.html', staff_members=staff_members)

@app.route('/edit-staff/<staff_id>', methods=['GET', 'POST'])
@nocache
def edit_staff(staff_id):
    staff_member = session.query(Staff).filter_by(staff_id=staff_id).first()

    if not staff_member:
        flash("Staff member not found.", "danger")
        return redirect('/view-staff')

    if request.method == 'POST':
        staff_name = request.form['staff_name']
        email_bv = request.form['email_bv']

        # Validate email
        if not email_bv.endswith("@banasthali.in"):
            flash("Invalid email. Staff email must end with '@banasthali.in'.", "danger")
            return redirect(f'/edit-staff/{staff_id}')

        # Check for duplicate email
        existing_email = session.query(Staff).filter(Staff.email_bv == email_bv, Staff.staff_id != staff_id).first()
        if existing_email:
            flash("Email is already in use by another staff member.", "danger")
            return redirect(f'/edit-staff/{staff_id}')

        # Update staff details
        staff_member.staff_name = staff_name
        staff_member.email_bv = email_bv
        session.commit()

        flash("Staff member details updated successfully.", "success")
        return redirect('/view-staff')

    return render_template('editstaff.html', staff_member=staff_member)

@app.route('/delete-staff/<staff_id>', methods=['POST'])
def delete_staff(staff_id):
    staff_member = session.query(Staff).filter_by(staff_id=staff_id).first()

    if not staff_member:
        flash("Staff member not found.", "danger")
        return redirect('/view-staff')

    # Also delete corresponding login entry
    session.query(Login).filter_by(email=staff_member.email_bv).delete()

    # Delete staff member
    session.delete(staff_member)
    session.commit()

    flash("Staff member deleted successfully.", "success")
    return redirect('/view-staff')

@app.route('/manage_students')
@nocache
def manage_students():
    return render_template('manage_student.html')

@app.route('/add_student', methods=['POST'])
def add_student():
    student_id=request.form['student_id']
    student_name = request.form['student_name']
    email = request.form['email']
    password = request.form['password']

    # Email validation: student email must contain an underscore before @banasthali.in
    student_email_regex = r"^[a-zA-Z0-9._%+-]+_[a-zA-Z0-9]+@banasthali\.in$"
    
    if not re.match(student_email_regex, email):
        flash("Invalid email: Please enter a valid student email address that includes an underscore ('_') before '@banasthali.in'.", "danger")
        return redirect(url_for('manage_students'))  # Redirect to manage students page if email is invalid
    
    # Hash the password before storing it
    hashed_password = generate_password_hash(password)

    # Create a new student record in the database
    new_student = Login(
        full_name=student_name,
        email=email,
        password=hashed_password
    )

    try:
        session.add(new_student)
        session.commit()
        flash("Student added successfully!", "success")
        return redirect(url_for('manage_students'))  # Redirect back after successful addition
    except IntegrityError:
        session.rollback()
        flash("Error: Email already exists. Please use a different one.", "danger")
        return redirect(url_for('manage_students')) 
    
@app.route('/viewstudents')
@nocache
def view_students():
    # Fetch all students from the database
    students = session.query(Student).all()
    return render_template('viewstudent.html', students=students)

@app.route('/edit_student/<string:student_id>', methods=['GET', 'POST'])
@nocache
def edit_student(student_id):
    # Fetch student by ID and handle editing
    student = session.query(Student).filter_by(ID=student_id).first()
    if request.method == 'POST':
        student.name = request.form.get('name')
        student.email = request.form.get('email')
        student.program = request.form.get('program')
        session.commit()
        flash("Student updated successfully.", "success")
        return redirect('/viewstudents')
    return render_template('editstudent.html', student=student)

@app.route('/delete_student/<string:student_id>', methods=['POST'])
def delete_student(student_id):
    try:
        # Find the student in the Student table
        student = session.query(Student).filter_by(ID=student_id).first()
        if not student:
            flash("Student not found.", "danger")
            return redirect('/viewstudents')

        # Delete the student (Cascade will remove related records)
        session.delete(student)

        # Delete corresponding login entry if exists
        login_entry = session.query(Login).filter_by(email=student.email).first()
        if login_entry:
            session.delete(login_entry)

        # Commit the transaction
        session.commit()
        flash("Student and related records deleted successfully.", "success")

    except Exception as e:
        session.rollback()  # Rollback changes in case of an error
        flash(f"An error occurred while deleting the student: {e}", "danger")

    return redirect('/viewstudents')

@app.route('/backup_data', methods=['GET'])
def backup_data():
    return render_template('backup.html')

@app.route('/backup', methods=['POST'])
def backup():
    batch = request.form.get('batch')  # Get selected batch from form
    session = Session()
    try:
        # Create a ZIP file in memory
        zip_buffer = BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            
            # Backup Students Table
            students = session.query(Student).filter_by(batch=batch).all()
            student_csv = StringIO()
            student_writer = csv.writer(student_csv)
            student_columns = [col.name for col in Student.__table__.columns]
            student_writer.writerow(student_columns)
            for student in students:
                row = [getattr(student, col) for col in student_columns]
                
                # Convert PDF paths into clickable URLs
                pdf_columns = ['resume_pdf', 'aadhar_card', 'result_10th', 'result_12th', 'latest_sem_marksheet']
                for col in pdf_columns:
                    if getattr(student, col):
                        row[student_columns.index(col)] = f"http://127.0.0.1:5000/uploads/{os.path.basename(getattr(student, col))}"
                
                student_writer.writerow(row)
                
            # Add all student-related PDFs to the ZIP
            # Add all student-related PDFs to the ZIP inside individual student folders
            for student in students:
                student_folder = f"pdfs/{student.roll_no}"  # Create a folder for each student inside ZIP
                pdf_columns = ['resume_pdf', 'aadhar_card', 'result_10th', 'result_12th', 'latest_sem_marksheet']
                
                for col in pdf_columns:
                    pdf_path = getattr(student, col)
                    if pdf_path:  # Check if the file exists
                        pdf_path = os.path.join("uploads", os.path.basename(pdf_path))
                        if os.path.exists(pdf_path):
                            zip_file.write(pdf_path, arcname=f"{student_folder}/{os.path.basename(pdf_path)}")


            zip_file.writestr(f"students_batch_{batch}.csv", student_csv.getvalue())
            
            # Backup Experience Table
            experiences = session.query(Experience).join(Student).filter(Student.batch == batch).all()
            experience_csv = StringIO()
            experience_writer = csv.writer(experience_csv)
            experience_columns = [col.name for col in Experience.__table__.columns]
            experience_writer.writerow(experience_columns)
            for exp in experiences:
                experience_writer.writerow([getattr(exp, col) for col in experience_columns])
            zip_file.writestr(f"experience_batch_{batch}.csv", experience_csv.getvalue())
            
            # Backup Education Table
            educations = session.query(Education).join(Student).filter(Student.batch == batch).all()
            education_csv = StringIO()
            education_writer = csv.writer(education_csv)
            education_columns = [col.name for col in Education.__table__.columns]
            education_writer.writerow(education_columns)
            for edu in educations:
                education_writer.writerow([getattr(edu, col) for col in education_columns])
            zip_file.writestr(f"education_batch_{batch}.csv", education_csv.getvalue())
            
            # Backup Projects Table
            projects = session.query(Projects).join(Student).filter(Student.batch == batch).all()
            project_csv = StringIO()
            project_writer = csv.writer(project_csv)
            project_columns = [col.name for col in Projects.__table__.columns]
            project_writer.writerow(project_columns)
            for project in projects:
                project_writer.writerow([getattr(project, col) for col in project_columns])
            zip_file.writestr(f"projects_batch_{batch}.csv", project_csv.getvalue())

        zip_buffer.seek(0)  # Move cursor to the start of the ZIP file
    finally:
        session.close()
    
    # Send ZIP file as a downloadable response
    return send_file(
        zip_buffer,
        mimetype='application/zip',
        as_attachment=True,
        download_name=f"backup_batch_{batch}.zip"
    )

@app.route('/delete_batch', methods=['POST'])
def delete_batch():
    data = request.get_json()
    batch = data.get("batch")

    if not batch:
        return jsonify({"message": "Batch not provided"}), 400

    session = Session()
    try:
        # Fetch emails of students in the selected batch
        students = session.query(Student).filter_by(batch=batch).all()
        student_emails = [student.email for student in students] if students else []

        # Delete students from the Student table
        session.query(Student).filter_by(batch=batch).delete(synchronize_session=False)

        # Delete users from the Login table whose emails match student emails
        if student_emails:
            session.query(Login).filter(Login.email.in_(student_emails)).delete(synchronize_session=False)

        session.commit()
        return jsonify({"message": f"All student data and corresponding login details for batch {batch} have been deleted."})

    except Exception as e:
        session.rollback()
        return jsonify({"message": f"Error: {str(e)}"}), 500
    finally:
        session.close()

@app.route('/logout')
@nocache
def logout():
    flask_session.pop('user_email', None)
    flask_session.clear()
    return redirect(url_for('index'))

@app.before_request
def check_user_logged_in():
    # List of protected routes
    protected_routes = ['homepage', 'studentaccount', 'staffaccount','homestaff','sort_students','search_student','homeadmin','managesystemsettings','configure_sender_email','manage_students','viewstudents','edit_student','manage_staff','view-staff','edit-staff']
    
    if request.endpoint in protected_routes:
        if 'user_email' not in flask_session:
            return redirect(url_for('login'))  # If user is not logged in, redirect to login

@app.teardown_appcontext
def shutdown_session(exception=None):
    session.close()




@app.route('/add_new_skill', methods=['POST'])
def add_new_skill():
    data = request.json
    skill_name = data.get('skill_name', '').strip().capitalize()

    if not skill_name:
        return jsonify({'success': False, 'error': 'Skill name cannot be empty.'})

    # Correct session-based query for your setup
    existing_skill = session.query(Skills).filter_by(skill_name=skill_name).first()
    
    if existing_skill:
        return jsonify({'success': False, 'error': 'Skill already exists.'})

    # Add new skill
    new_skill = Skills(skill_name=skill_name)
    session.add(new_skill)
    session.commit()

    return jsonify({'success': True, 'skill_id': new_skill.skill_id})

if __name__ == '__main__':
    initialize_admin_user() 
    app.run(debug=True)