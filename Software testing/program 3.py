from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Launch Chrome
driver = webdriver.Chrome()
driver.maximize_window()

try:
    # Open the website
    driver.get("https://automationexercise.com/products")

    wait = WebDriverWait(driver, 10)

    # Select Category: Women
    women = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[@href='#Women']"))
    )
    women.click()

    # Select Subcategory: Dress
    dress = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[contains(text(),'Dress')]"))
    )
    dress.click()

    print("Category selected: Women -> Dress")

    # Wait for products to load
    wait.until(
        EC.presence_of_all_elements_located((By.CLASS_NAME, "productinfo"))
    )

    # Get all product names and prices
    products = driver.find_elements(By.CLASS_NAME, "productinfo")

    print("\nProducts costing less than Rs. 1000:\n")

    for product in products:
        name = product.find_element(By.TAG_NAME, "p").text
        price = product.find_element(By.TAG_NAME, "h2").text

        # Extract numeric price
        amount = int(''.join(filter(str.isdigit, price)))

        if amount < 1000:
            print(f"{name} --> {price}")

except Exception as e:
    print("Test Failed")
    print(e)

finally:
    driver.quit()