from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import urllib.parse

def scrape_foundit_jobs(search_query):
    """Scrape jobs from foundit.in based on search query and include job URL."""
    print(f"\n🔍 Searching for '{search_query}' jobs... Please wait! 🚀", end="", flush=True)

    options = webdriver.ChromeOptions()
    # options.add_argument("--headless")  # Run without opening browser
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-position=-10000,-10000")  # Moves window off-screen
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--ignore-certificate-errors")
    options.add_argument("--ignore-ssl-errors=yes")
    options.set_capability("acceptInsecureCerts", True)
    options.set_capability("goog:loggingPrefs", {'browser': 'ALL'})


    driver = webdriver.Chrome(options=options)
    results = []

    try:
        driver.get("https://www.foundit.in/")
        print("⌛ Fetching jobs... Hang tight! 🔄")

        # Wait for the div to be clickable
        div_element = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "heroSectionDesktop-skillsAutoComplete"))
        )
        # Click the div
        try:
            div_element.click()
        except:
            driver.execute_script("arguments[0].click();", div_element)

        # Wait for the input to be clickable
        input_element = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.ID, "heroSectionDesktop-skillsAutoComplete--input"))
        )
        # Click the input
        try:
            input_element.click()
        except:
            driver.execute_script("arguments[0].click();", input_element)

        input_element.send_keys(search_query)
        input_element.send_keys(Keys.ENTER)

        time.sleep(5)  # Allow page to load

        job_titles = driver.find_elements(By.CLASS_NAME, "jobTitle")
        company_names = driver.find_elements(By.CLASS_NAME, "companyName")
        locations = driver.find_elements(By.CSS_SELECTOR, ".details.location")
        job_links_elements = driver.find_elements(By.CSS_SELECTOR, ".jobTupleHeader a") # Assuming the link is within this structure

        print(f"Number of job titles found: {len(job_titles)}")
        print(f"Number of company names found: {len(company_names)}")
        print(f"Number of locations found: {len(locations)}")
        print(f"Number of job links found: {len(job_links_elements)}")

         # Generate base URL
        encoded_query = urllib.parse.quote(search_query)
        base_url = f"https://www.foundit.in/srp/results?query={encoded_query}"

        count = min(len(job_titles), len(company_names), len(locations))

        for i in range(count):
            title_text = job_titles[i].text.strip()
            company_text = company_names[i].text.strip()
            location_text = locations[i].text.strip()
            results.append((title_text, company_text, location_text, base_url))

    except Exception as e:
        print(f"Scraping error: {e}")
    finally:
        driver.quit()

    return results

if __name__ == '__main__':
    query = input("enter your job search:")
    jobs = scrape_foundit_jobs(query)
    if jobs:
        print(f"\nFound {len(jobs)} jobs for '{query}':")
        for job in jobs:
            print(f"- Title: {job['title']}")
            print(f"  Company: {job['company']}")
            print(f"  Location: {job['location']}")
            print(f"  Link: {job['link']}")
            print("-" * 30)
    else:
        print("No jobs found or an error occurred.")


# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.support.ui import WebDriverWait
# from selenium.webdriver.support import expected_conditions as EC
# from selenium.webdriver.common.keys import Keys
# import time

# def scrape_foundit_jobs(search_query):
#     """Scrape jobs from foundit.in based on search query."""
#     print(f"\n🔍 Searching for '{search_query}' jobs... Please wait! 🚀", end="", flush=True)
    
#     options = webdriver.ChromeOptions()
#     # options.add_argument("--headless")  # Run without opening browser
#     options.add_argument("--disable-gpu")
#     options.add_argument("--no-sandbox")
#     options.add_argument("--disable-dev-shm-usage")
#     options.add_argument("--window-position=-10000,-10000")  # Moves window off-screen

#     driver = webdriver.Chrome(options=options)
#     results = []

#     try:
#         driver.get("https://www.foundit.in/")
#         print("⌛ Fetching jobs... Hang tight! 🔄")
        
#         input_element = WebDriverWait(driver, 5).until(
#             EC.element_to_be_clickable((By.ID, "heroSectionDesktop-skillsAutoComplete--input"))
#         )
#         input_element.send_keys(search_query)
#         input_element.send_keys(Keys.ENTER)

#         time.sleep(2)  # Allow page to load

#         job_titles = driver.find_elements(By.CLASS_NAME, "jobTitle")
#         company_names = driver.find_elements(By.CLASS_NAME, "companyName")
#         locations = driver.find_elements(By.CSS_SELECTOR, ".details.location")

#         if not job_titles:
#             print("\n❌ No jobs found for the given search query.")
#         else:
#             print("\n✅ Successfully retrieved job listings!")

#         for i in range(min(len(job_titles), len(company_names), len(locations))):
#             results.append({
#                 "title": job_titles[i].text.strip(),
#                 "company": company_names[i].text.strip(),
#                 "location": locations[i].text.strip()
#             })

#     except Exception as e:
#         print(f"Scraping error: {e}")
#     finally:
#         driver.quit()

#     return results





    # App title
