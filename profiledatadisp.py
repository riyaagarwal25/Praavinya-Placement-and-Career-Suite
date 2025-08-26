from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Projects, Experience, Education, Skills, Student

engine = create_engine('sqlite:///university.db', echo=True)
Session = sessionmaker(bind=engine)
session = Session()

# Query the Projects Table
projects_data = session.query(Projects).all()
print("Projects Data:")
for project in projects_data:
    print(f"Project ID: {project.project_id}, Title: {project.title}, Start Date: {project.start_date}, End Date: {project.end_date}, Description: {project.description}, Student ID: {project.student_id}")
print("\n")


# Query the Experience Table
experience_data = session.query(Experience).all()
print("Experience Data:")
for experience in experience_data:
    print(f"Experience ID: {experience.exp_id}, Company: {experience.company_name}, Role: {experience.role}, Start Date: {experience.start_date}, End Date: {experience.end_date}, Description: {experience.description}, Student ID: {experience.student_id}")
print("\n")

# Query the Education Table
education_data = session.query(Education).all()
print("Education Data:")
for education in education_data:
    print(f"Education ID: {education.edu_id}, Institution: {education.institution_name}, Degree: {education.degree}, Field of Study: {education.field_of_study}, Start Date: {education.start_date}, End Date: {education.end_date}, CGPA: {education.cgpa}, Student ID: {education.student_id}")


 # Query the Skills Table
skills_data = session.query(Skills).all()
print("skills Data:")
for skill in skills_data:
    print(f"skill ID: {skill.skill_id}, skill name: {skill.skill_name}")
print("\n")   