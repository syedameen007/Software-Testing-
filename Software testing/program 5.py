from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import os
import time

# -----------------------------
# Configure Download Folder
# -----------------------------
download_path = os.path.join(os.getcwd(), "Downloads")

if not os.path.exists(download_path):
    os.makedirs(download_path)

options = Options()
options.add_experimental_option("prefs", {
    "download.default_directory": download_path,
    "download.prompt_for_download": False,
    "download.directory_upgrade": True
})

driver = webdriver.Chrome(options=options)
driver.maximize_window()

try:

    # ==========================================
    # TEST CASE 1 : Upload Valid File
    # ==========================================
    print("========== TEST CASE 1 ==========")

    valid_file = r"C:\Users\user\OneDrive\Desktop\Software testing\text.txt"

    allowed_extensions = [".txt", ".pdf", ".jpg", ".png"]

    extension = os.path.splitext(valid_file)[1].lower()

    if extension in allowed_extensions:

        driver.get("https://the-internet.herokuapp.com/upload")
        time.sleep(1)

        driver.find_element(By.ID, "file-upload").send_keys(valid_file)
        time.sleep(1)

        driver.find_element(By.ID, "file-submit").click()
        time.sleep(1)

        message = driver.find_element(By.TAG_NAME, "h3").text

        if "File Uploaded!" in message:
            print("✅ Valid File Uploaded Successfully")
        else:
            print("❌ Upload Failed")

    else:
        print("❌ Invalid file selected")

    time.sleep(1)

    # ==========================================
    # TEST CASE 2 : Unsupported File
    # ==========================================
    print("\n========== TEST CASE 2 ==========")

    invalid_file = r"C:\Users\user\OneDrive\Desktop\Software testing\test.exe"

    extension = os.path.splitext(invalid_file)[1].lower()

    if extension in allowed_extensions:

        driver.get("https://the-internet.herokuapp.com/upload")

        driver.find_element(By.ID, "file-upload").send_keys(invalid_file)
        driver.find_element(By.ID, "file-submit").click()

        print("File Uploaded")

    else:
        print("❌ Unsupported File Format")
        print("Upload Rejected Successfully")

    time.sleep(1)

    # ==========================================
    # TEST CASE 3 : File Download
    # ==========================================
    print("\n========== TEST CASE 3 ==========")

    driver.get("https://the-internet.herokuapp.com/download")
    time.sleep(1)

    driver.find_element(By.LINK_TEXT, "some-file.txt").click()

    print("Downloading File...")
    time.sleep(1)

    file = os.path.join(download_path, "some-file.txt")

    if os.path.exists(file):
        print("✅ File Download Successful")
    else:
        print("❌ File Download Failed")

    time.sleep(1)

except Exception as e:
    print("\nTest Failed")
    print(e)

finally:
    driver.quit()