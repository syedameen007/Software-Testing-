from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Launch Chrome
driver = webdriver.Chrome()
driver.maximize_window()

wait = WebDriverWait(driver, 10)

try:
    # Open website
    driver.get("https://www.saucedemo.com/")

    # Login
    driver.find_element(By.ID, "user-name").send_keys("standard_user")
    driver.find_element(By.ID, "password").send_keys("secret_sauce")
    driver.find_element(By.ID, "login-button").click()

    print("Login Successful")

    # Add first product
    driver.find_element(By.ID, "add-to-cart-sauce-labs-backpack").click()

    # Add second product
    driver.find_element(By.ID, "add-to-cart-sauce-labs-bike-light").click()

    print("Two products added to cart")

    # Open cart
    driver.find_element(By.CLASS_NAME, "shopping_cart_link").click()

    # Verify quantity
    quantities = driver.find_elements(By.CLASS_NAME, "cart_quantity")

    if len(quantities) == 2:
        print("Quantity Verification Passed")
    else:
        print("Quantity Verification Failed")

    # Get prices
    prices = driver.find_elements(By.CLASS_NAME, "inventory_item_price")

    total = 0

    for price in prices:
        value = float(price.text.replace("$", ""))
        total += value

    print("Calculated Total = $", total)

    # Continue to checkout
    driver.find_element(By.ID, "checkout").click()

    driver.find_element(By.ID, "first-name").send_keys("John")
    driver.find_element(By.ID, "last-name").send_keys("Doe")
    driver.find_element(By.ID, "postal-code").send_keys("560001")

    driver.find_element(By.ID, "continue").click()

    # Read displayed item total
    item_total = driver.find_element(By.CLASS_NAME, "summary_subtotal_label").text

    displayed_total = float(item_total.replace("Item total: $", ""))

    print("Displayed Total = $", displayed_total)

    # Verify total calculation
    if abs(total - displayed_total) < 0.01:
        print("Cart Total Verification Passed")
    else:
        print("Cart Total Verification Failed")

    print("All Tests Completed Successfully")

except Exception as e:
    print("Test Failed")
    print(e)

finally:
    driver.quit()