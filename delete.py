from sqlalchemy import delete
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from database import Login, Student, Staff, StudentSkills, Projects, Experience, Achievements, Education, Skills

engine = create_engine('sqlite:///university.db', echo=True)
Session = sessionmaker(bind=engine)
session = Session()
# Delete all records from the login table
#session.query(Login).delete()
session.query(Skills).delete()
# session.query(Staff).delete()
session.query(StudentSkills).delete()
# session.query(Student).delete()

# session.query(Projects).delete()
# session.query(Experience).delete()
# session.query(Education).delete()

# Commit the transaction
session.commit()

print("All data from the 'login' table has been deleted.")
