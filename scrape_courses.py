from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import random

def get_course_info(search_query):
    # Setup Selenium WebDriver with webdriver_manager
    options = webdriver.ChromeOptions()
    #options.add_argument('--headless')  # Run in background
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    options.add_argument("--window-position=-10000,-10000")  # Moves window off-screen
    options.add_argument("--window-size=1920,1080")
    options.add_argument("user-agent=Mozilla/5.0")
    
    
    try:
        # Navigate to Simplilearn search page
        driver.get("https://www.simplilearn.com/search-new")
        
        # Locate and click on search bar
        search_bar = driver.find_element(By.ID, "searchpage_search")
        search_bar.click()
        
        # Enter search query and press enter
        search_bar.send_keys(search_query)
        search_bar.send_keys(Keys.RETURN)
        
        time.sleep(10)  # Wait for search results to load
        
        # Find course cards
        courses = driver.find_elements(By.CLASS_NAME, "new-search-list")
        
        course_data = []
        for course in courses[:12]:  # Get details of first 10 courses
            try:
                # Extract course link
                link_element = course.find_element(By.TAG_NAME, "a")
                course_link = link_element.get_attribute("href")
                
                # Extract course title
                title_element = course.find_element(By.CLASS_NAME, "search-cat-info").find_element(By.TAG_NAME, "h4")
                course_title = title_element.text.strip()
                
                # Extract duration information
                duration_elements = course.find_element(By.CLASS_NAME, "search-duration-info").find_elements(By.TAG_NAME, "li")
                duration = " | ".join([d.text.strip() for d in duration_elements])
                
                
                # Store extracted information
                course_data.append({
                    "title": course_title,
                    "link": course_link,
                    "duration": duration,
                
                })
            except Exception as e:
                print(f"Error extracting course details: {e}")
                continue
    finally:
        driver.quit()
    
    return course_data

# For testing purposes
if __name__ == "__main__":
    user_input = input("Enter your course search: ")
    print(get_course_info(user_input))



# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.common.keys import Keys
# from selenium.webdriver.chrome.service import Service
# from selenium.webdriver.chrome.options import Options
# import time
# import re

# def clean_course_title(course_text):
#     """
#     Clean and extract a concise course title
#     """
#     # Remove extra whitespaces
#     course_text = ' '.join(course_text.split())
    
#     # Define patterns to remove
#     patterns_to_remove = [
#         r'\d+\.\d+\s*\(\d+\)',  # Rating and review count
#         r'Duration:\s*\d+\s*\w+',  # Duration
#         r'Next\s*Cohort\s*Starts\s*on:\s*[^0-9]*\d+\s*\w+\s*\d{4}',  # Cohort start date
#         r'\+\d+',  # Additional info like "+8"
#         r'\d+\s*days?\s*left!?',  # Days left
#         r'Certification',  # Remove "Certification" prefix
#         r'Training',  # Remove "Training" 
#         r'Career\s*Aligned\s*Learning\s*Path',  # Remove "Career Aligned Learning Path"
#     ]
    
#     # Remove specified patterns
#     for pattern in patterns_to_remove:
#         course_text = re.sub(pattern, '', course_text, flags=re.IGNORECASE)
    
#     # Remove extra whitespaces and trim
#     course_text = ' '.join(course_text.split())
    
#     return course_text

# def parse_course_details(course_text):
#     """
#     Parse the course text to extract different components
#     """
#     # Remove extra whitespaces
#     course_text = ' '.join(course_text.split())
    
#     # Clean and extract concise title first
#     clean_title = clean_course_title(course_text)
    
#     # Extract skills covered (only first 3 non-empty skills)
#     skills_elements = course.find_element(By.CLASS_NAME, "search_skills_covered").find_elements(By.TAG_NAME, "li") # type: ignore
#     skills = [skill.text.strip() for skill in skills_elements if skill.text.strip()][:3]

#     # Try to extract next cohort start date
#     cohort_match = re.search(r'Next\s*Cohort\s*Starts\s*on:\s*([^0-9]*\d+\s*\w+\s*\d{4})', course_text, re.IGNORECASE)
#     next_cohort = cohort_match.group(1) if cohort_match else "Next cohort date not specified"
    
#     # Remove cohort start date from the text
#     if cohort_match:
#         course_text = course_text.replace(cohort_match.group(0), '').strip()
    
#     # Try to extract duration
#     duration_match = re.search(r'Duration:\s*(\d+\s*\w+)', course_text)
#     duration = duration_match.group(1) if duration_match else "Duration not specified"
    
#     # Remove duration from the text
#     if duration_match:
#         course_text = course_text.replace(duration_match.group(0), '').strip()
    
#     # Try to extract rating
#     rating_match = re.search(r'(\d+\.\d+)\s*\((\d+)\)', course_text)
#     rating = rating_match.group(1) if rating_match else "No rating"
#     total_reviews = rating_match.group(2) if rating_match else "0"
    
#     # Remove rating from the text
#     if rating_match:
#         course_text = course_text.replace(rating_match.group(0), '').strip()
    
#     return {
#         "title": clean_title,
#         "skills": skills,
#         "duration": duration,
#         "rating": rating,
#         "total_reviews": total_reviews,
#         "next_cohort": next_cohort
#     }

# # Rest of the code remains the same as in the previous implementation

# def fetch_courses(search_query):
#     # Configure Chrome options
#     chrome_options = Options()
#     chrome_options.add_argument("--no-sandbox")
#     chrome_options.add_argument("--disable-dev-shm-usage")
    
#     # Setup Selenium WebDriver
#     service = Service()  # This will automatically find the ChromeDriver
#     driver = webdriver.Chrome(service=service, options=chrome_options)
    
#     courses_list = []
    
#     try:
#         driver.get("https://www.simplilearn.com/search-new")
        
#         # Longer wait time to allow the page to fully load
#         time.sleep(10)  

#         # Locate and click on the search bar
#         search_bar = driver.find_element(By.ID, "searchpage_search")
#         search_bar.click()
        
#         # Enter search query and press enter
#         search_bar.send_keys(search_query)
#         search_bar.send_keys(Keys.RETURN)

#         # Longer wait time for search results to load
#         time.sleep(10)  

#         # Find course cards
#         courses = driver.find_elements(By.CLASS_NAME, "new-search-list")
        
#         if not courses:
#             print("No courses found!")
#         else:
#             for course in courses[:10]:  # Get first 10 results
#                 try:
#                     # Extract course title and link from the anchor tag
#                     link_element = course.find_element(By.TAG_NAME, "a")
#                     course_link = link_element.get_attribute("href")
#                     course_text = link_element.text.strip()

#                     # Parse course details
#                     parsed_course = parse_course_details(course_text)
#                     parsed_course["link"] = course_link

#                     courses_list.append(parsed_course)

#                 except Exception as e:
#                     print(f"Error extracting course details: {e}")

#     except Exception as e:
#         print(f"Error: {e}")
    
#     finally:
#         driver.quit()
    
#     return courses_list
