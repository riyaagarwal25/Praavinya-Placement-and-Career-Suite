import os
from sqlalchemy import Column, Integer, String, create_engine,event, ForeignKey,VARCHAR, CHAR, DECIMAL, BLOB, Boolean, MetaData, Date
from sqlalchemy.engine import Engine
from sqlalchemy.orm import declarative_base, sessionmaker,relationship
from sqlalchemy.ext.declarative import declarative_base
#TABLE NAMES:Student, Staff, Skills, JobProfile, Achievements, StudentSkills, StudentJobProfile, StudentAchievement, Login
Base = declarative_base()

class SystemConfig(Base):
    __tablename__ = 'system_config'

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_name = Column(String(50), unique=True, nullable=False)
    config_value = Column(String(100), nullable=False)

class Student(Base):
    __tablename__ = 'student'

    roll_no = Column(Integer, primary_key=True, nullable=False)
    enrolment_no = Column(String(20), unique=True, nullable=False)
    first_name = Column(String(50), nullable=False)
    middle_name = Column(String(50), nullable=True)
    last_name = Column(String(50), nullable=True)
    name = Column(String(150), nullable=False)  # Full name
    ID = Column(String(10), unique=True, nullable=False)
    program = Column(String(30), nullable=False)
    section = Column(CHAR(1), nullable=True)
    branch = Column(String(8), nullable=False)
    batch = Column(Integer, nullable=False)
    phone_no = Column(String(15), unique=True, nullable=False)
    whatsapp_no = Column(String(15), unique=True, nullable=True)
    personal_email = Column(String(50), unique=True, nullable=True)
    email = Column(String(50), unique=True, nullable=False)
    parents_contact = Column(String(15), nullable=True)
    landline_no = Column(String(15), nullable=True)
    father_name = Column(String(100), nullable=True)
    mother_name = Column(String(100), nullable=True)
    dob = Column(Date, nullable=True)
    address = Column(String(255), nullable=False)
    district = Column(String(50), nullable=True)
    state = Column(String(50), nullable=True)
    pin_code = Column(String(10), nullable=True)
    aadhar_number = Column(String(16), unique=True, nullable=True)
    pan_number = Column(String(10), unique=True, nullable=True)
    passport_number = Column(String(20), unique=True, nullable=True)
    language = Column(String(255))
    
    # Academic details
    x_total_marks = Column(Integer, nullable=True)
    x_marks_obtained = Column(Integer, nullable=True)
    x_percentage = Column(DECIMAL(5, 2), nullable=True)
    x_year_of_passing = Column(Integer, nullable=True)
    x_board = Column(String(50), nullable=True)
    
    xii_total_marks = Column(Integer, nullable=True)
    xii_marks_obtained = Column(Integer, nullable=True)
    xii_percentage = Column(DECIMAL(5, 2), nullable=True)
    xii_year_of_passing = Column(Integer, nullable=True)
    xii_board = Column(String(50), nullable=True)
    
    skills = Column(String(50), nullable=False)
    cgpa = Column(DECIMAL(4, 2), nullable=True)
    sgpa_1 = Column(DECIMAL(4, 2), nullable=True)
    sgpa_2 = Column(DECIMAL(4, 2), nullable=True)
    sgpa_3 = Column(DECIMAL(4, 2), nullable=True)
    sgpa_4 = Column(DECIMAL(4, 2), nullable=True)
    sgpa_5 = Column(DECIMAL(4, 2), nullable=True)
    sgpa_6 = Column(DECIMAL(4, 2), nullable=True)
    sgpa_7 = Column(DECIMAL(4, 2), nullable=True)
    sgpa_8 = Column(DECIMAL(4, 2), nullable=True)
    
    # Internship and Placement details
    two_months_internship = Column(Boolean, nullable=False, default=False)
    two_months_internship_company = Column(String(100))
    two_months_internship_stipend = Column(DECIMAL(10, 2))
    two_months_internship_document = Column(String(100))
    
    six_months_internship = Column(Boolean, nullable=False, default=False)
    six_months_internship_company = Column(String(100))
    six_months_internship_stipend = Column(DECIMAL(10, 2))
    six_months_internship_document = Column(String(100))
    
    full_time_placement = Column(Boolean, nullable=False, default=False)
    full_time_placement_company = Column(String(100))
    full_time_placement_package = Column(DECIMAL(10, 2))
    full_time_placement_document = Column(String(100))
    
    # Documents
    resume_pdf = Column(String(100))
    aadhar_card = Column(String(100), nullable=False)
    result_10th = Column(String(100), nullable=False)
    result_12th = Column(String(100), nullable=False)
    latest_sem_marksheet = Column(String(100), nullable=False)
    
    experiences = relationship("Experience", backref="student", cascade="all, delete-orphan")
    projects = relationship("Projects", backref="student", cascade="all, delete-orphan")
    education = relationship("Education", backref="student", cascade="all, delete-orphan")
    achievements = relationship("StudentAchievement", backref="student", cascade="all, delete-orphan")
    student_skills = relationship("StudentSkills", backref="student", cascade="all, delete-orphan")
    student_job_profiles = relationship("StudentJobProfile", backref="student", cascade="all, delete-orphan")

    
# Staff Table
class Staff(Base):
    __tablename__ = 'staff'

    staff_id = Column(VARCHAR(10), primary_key=True, nullable=False)
    staff_name = Column(String(50), nullable=False)
    email_bv = Column(String(40), unique=True, nullable=False)

# Skills Table
class Skills(Base):
    __tablename__ = 'skills'

    skill_id = Column(Integer, primary_key=True, nullable=False,autoincrement=True)
    skill_name = Column(String(100), unique=True, nullable=False)

# Job Profile Table
class JobProfile(Base):
    __tablename__ = 'job_profile'

    jid = Column(Integer, primary_key=True, nullable=False)
    roll_no = Column(Integer, nullable=False)
    role = Column(String(50), nullable=False)
    company = Column(String(50), nullable=False)
    description = Column(String(150), nullable=False)
    platform = Column(String(20), nullable=False)
    application_deadline = Column(String(10), nullable=False)
    location = Column(String(10), nullable=False)

# Achievements Table
class Achievements(Base):
    __tablename__ = 'achievements'

    roll_no = Column(Integer, ForeignKey('job_profile.roll_no'), nullable=False)
    aid = Column(String(3), primary_key=True, nullable=False)
    event_name = Column(String(50), nullable=False)
    purpose = Column(String(100), nullable=False)
    verification = Column(BLOB, nullable=False)
    result = Column(String(15), nullable=False)
    event_date = Column(String(10), nullable=False)

# Association Table for Student-Skills
class StudentSkills(Base):
    __tablename__ = 'student_skills'

    student_id = Column(Integer, ForeignKey('student.roll_no', ondelete="CASCADE"), primary_key=True)
    skill_id = Column(Integer, ForeignKey('skills.skill_id'), primary_key=True)

class StudentJobProfile(Base):
    __tablename__ = 'student_job_profile'

    student_id = Column(Integer, ForeignKey('student.roll_no', ondelete="CASCADE"), primary_key=True)
    job_id = Column(Integer, ForeignKey('job_profile.jid'), primary_key=True)

class StudentAchievement(Base):
    __tablename__ = 'student_achievement'

    student_id = Column(Integer, ForeignKey('student.roll_no', ondelete="CASCADE"), primary_key=True)
    achievement_id = Column(Integer, ForeignKey('achievements.aid'), primary_key=True)

class Projects(Base):
    __tablename__ = 'projects'

    project_id = Column(String(5), primary_key=True, nullable=False)
    title = Column(String(100), nullable=False)
    start_date = Column(String(20), nullable=False)
    end_date = Column(String(20), nullable=False)
    description = Column(String(500), nullable=False)
    student_id = Column(Integer, ForeignKey('student.roll_no', ondelete="CASCADE"), nullable=False)

class Experience(Base):
    __tablename__ = 'experience'

    exp_id = Column(String(5), primary_key=True, nullable=False)
    company_name = Column(String(100), nullable=False)
    role = Column(String(50), nullable=False)
    start_date = Column(String(20), nullable=False)
    end_date = Column(String(20), nullable=False)
    description = Column(String(500), nullable=False)
    student_id = Column(Integer, ForeignKey('student.roll_no', ondelete="CASCADE"), nullable=False)

class Education(Base):
    __tablename__ = 'education'

    edu_id = Column(String(5), primary_key=True, nullable=False)
    institution_name = Column(String(100), nullable=False)
    degree = Column(String(50), nullable=False)
    field_of_study = Column(String(50), nullable=False)
    start_date = Column(String(20), nullable=False)
    end_date = Column(String(20), nullable=False)
    cgpa = Column(String(5))
    student_id = Column(Integer, ForeignKey('student.roll_no', ondelete="CASCADE"), nullable=False)
    description = Column(String(500))

# Login Table
class Login(Base):
    __tablename__ = 'login'

    id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(50), nullable=False)
    email = Column(String(50), unique=True, nullable=False)
    password = Column(String(100), nullable=False)
    first_login = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)

@event.listens_for(Engine, "connect")
def enforce_foreign_keys(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

# Database connection setup
engine = create_engine('sqlite:///university.db')  
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
session = Session()

def create_initial_config():
    existing_config = session.query(SystemConfig).filter_by(config_name='sender_email').first()
    if not existing_config:
        new_config = SystemConfig(config_name='sender_email', config_value='praavinya.ai@gmail.com')
        session.add(new_config)
        session.commit()

create_initial_config()


#Student.__table__.drop(engine)
#Login.__table__.drop(engine)
#Experience.__table__.drop(engine)
#Projects.__table__.drop(engine)
#Education.__table__.drop(engine)

#Skills.__table__.drop(engine)
#StudentSkills.__table__.drop(engine)
#StudentJobProfile.__table__.drop(engine)
#StudentAchievement.__table__.drop(engine)


'''
metadata = MetaData()
metadata.reflect(bind=engine)

print(f"Total number of tables: {len(metadata.tables)}")
print("Tables:", metadata.tables.keys())'''
