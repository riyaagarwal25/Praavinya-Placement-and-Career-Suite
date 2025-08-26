from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Login, Student, Staff, Skills, StudentSkills, JobProfile, StudentJobProfile, SystemConfig, engine, Session, session,Projects, Education, Experience
def display_login_table():
    users = session.query(Login).all()
    if not users:
        print("No data found in the Login table.")
        return
    for user in users:
        print(f"ID: {user.id}, Name: {user.full_name}, Email: {user.email}, Password: {user.password}, first_login: {user.first_login}")
        print("-" * 50)

def display_student_table():
    students = session.query(Student).all()
    if not students:
        print("No data found in the Student table.")
        return
    for student in students:
        print(f"Roll No: {student.roll_no}, Name: {student.name}, ID: {student.ID}, Program: {student.program}, Section: {student.section}, Branch: {student.branch}, Batch: {student.batch}, Phone No: {student.phone_no}, Email: {student.email}, CGPA: {student.cgpa}, Skills: {student.skills}, resume_pdf: {student.resume_pdf}")
        print("-" * 50)

def display_staff_table():
    staffs= session.query(Staff).all()
    if not staffs:
        print("No data found in the Staff table.")
        return
    for staff in staffs:
        print(f"ID: {staff.staff_id}, Name: {staff.staff_name}, Email: {staff.email_bv}")

def display_skills_table():
    skills= session.query(Skills).all()
    if not skills:
        print("No data found in the Skills table.")
        return
    for skill in skills:
        print(f" SkillID: {skill.skill_id},Skill Name: {skill.skill_name}")
        print("-" * 50)

def display_Studentskills_table():
    s_skills= session.query(StudentSkills).all()
    if not s_skills:
        print("No data found in the StudentSkills table.")
        return
    for s_skill in s_skills:
        print(f"StudentID: {s_skill.student_id}, SkillID: {s_skill.skill_id}")
        print("-" * 50)

def display_job_profiles():
    job_profiles = session.query(JobProfile).all()
    if not job_profiles:
        print("No data found in the JobProfile table.")
        return
    for job in job_profiles:
        print(f"ID: {job.jid}, Roll No: {job.roll_no}, Role: {job.role}, Company: {job.company}, "
              f"Description: {job.description}, Platform: {job.platform}, "
              f"Application Deadline: {job.application_deadline}, Location: {job.location}")
        print("-" * 50)

def display_student_job_profiles():
    student_job_profiles = session.query(StudentJobProfile).all()
    if not student_job_profiles:
        print("No data found in the StudentJobProfile table.")
        return
    for record in student_job_profiles:
        print(f"Student ID: {record.student_id}, Job ID: {record.job_id}")
        print("-" * 50)


def display_projects_table():
    projects = session.query(Projects).all()
    if not projects:
        print("No data found in the Projects table.")
        return
    for project in projects:
        print(f"Project ID: {project.project_id}, Title: {project.title}, Start Date: {project.start_date}, "
              f"End Date: {project.end_date}, Description: {project.description}, Student ID: {project.student_id}")
        print("-" * 50)

def display_education_table():
    education_records = session.query(Education).all()
    if not education_records:
        print("No data found in the Education table.")
        return
    for education in education_records:
        print(f"Education ID: {education.edu_id}, Institution: {education.institution_name}, Degree: {education.degree}, "
              f"Field of Study: {education.field_of_study}, Start Date: {education.start_date}, "
              f"End Date: {education.end_date}, CGPA: {education.cgpa}, Student ID: {education.student_id}")
        print("-" * 50)

def display_experience_table():
    experiences = session.query(Experience).all()
    if not experiences:
        print("No data found in the Experience table.")
        return
    for experience in experiences:
        print(f"Experience ID: {experience.exp_id}, Role: {experience.role}, Company: {experience.company_name}, "
              f"Start Date: {experience.start_date}, End Date: {experience.end_date}, "
              f"Description: {experience.description}, Student ID: {experience.student_id}")
        print("-" * 50)
   
   
'''      
def delete_login_entry(login_id):
    session = Session()
    try:
        login_entry = session.query(Login).filter_by(id=login_id).first()
        if login_entry:
            session.delete(login_entry)
            session.commit()
            print(f"Login entry with ID {login_id} deleted successfully.")
        else:
            print(f"No login entry found with ID {login_id}.")
    except Exception as e:
        session.rollback()
        print(f"Error occurred while deleting login entry: {e}")
    finally:
        session.close()

# Call the function
delete_login_entry(5)

      
def delete_experience(exp_id):
    experience = session.query(Experience).filter_by(exp_id=exp_id).first()
    
    if experience:
        session.delete(experience)
        session.commit()
        print(f"Experience with ID {exp_id} deleted successfully.")
    else:
        print(f"No experience found with ID {exp_id}.")

# Example usage
delete_experience("2216370_E1")
'''

# Main function to display both tables
if __name__ == "__main__":
    print("Displaying Login Table Data:")
    display_login_table()
    display_student_table()
    display_Studentskills_table()

