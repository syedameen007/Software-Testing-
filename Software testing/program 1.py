from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

driver = webdriver.Chrome()
driver.maximize_window()

try:
    # ==========================================
    # TEST CASE 1: Invalid Login
    # ==========================================
    print("Running Test Case 1: Invalid Login")

    driver.get("https://the-internet.herokuapp.com/login")

    driver.find_element(By.ID, "username").send_keys("wronguser")
    driver.find_element(By.ID, "password").send_keys("wrongpassword")
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()

    error = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.ID, "flash"))
    )

    if "Your username is invalid!" in error.text:
        print("✅ Test Case 1 Passed")
    else:
        print("❌ Test Case 1 Failed")

    # ==========================================
    # TEST CASE 2: Contact Form
    # ==========================================
    print("\nRunning Test Case 2: Contact Form Submission")

    driver.get("https://automationexercise.com/contact_us")

    WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.NAME, "name"))
    )

    driver.find_element(By.NAME, "name").send_keys("John Doe")
    driver.find_element(By.NAME, "email").send_keys("john@example.com")
    driver.find_element(By.NAME, "subject").send_keys("Selenium Test")
    driver.find_element(By.NAME, "message").send_keys("This is a Selenium automation test.")

    # Change this path to a file that exists on your computer
    file_path = r"C:\Users\user\OneDrive\Desktop\Software testing\program 1.py"
    driver.find_element(By.NAME, "upload_file").send_keys(file_path)

    driver.find_element(By.NAME, "submit").click()

    # Accept alert
    WebDriverWait(driver, 10).until(EC.alert_is_present())
    driver.switch_to.alert.accept()

    success = WebDriverWait(driver, 10).until(
        EC.visibility_of_element_located((By.CSS_SELECTOR, ".status.alert.alert-success"))
    )

    if "Success" in success.text:
        print("✅ Test Case 2 Passed")
    else:
        print("❌ Test Case 2 Failed")

except Exception as e:
    print("\n❌ Test Failed")
    print(e)

finally:
    driver.quit()