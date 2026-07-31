import os
import tempfile
import time
from threading import Thread
from http.server import SimpleHTTPRequestHandler, HTTPServer
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==============================================================================
# LOCAL HTML ENVIRONMENT SETUP (Simulates Main Page + New Tab Details Page)
# ==============================================================================
MAIN_PAGE_HTML = """<!DOCTYPE html>
<html>
<head><title>Product Catalog</title></head>
<body style="font-family: Arial; padding: 20px;">
    <h2>Product Dashboard</h2>
    <div style="border: 1px solid #ccc; padding: 15px; width: 250px;">
        <h3>Wireless Headphones</h3>
        <button id="viewDetailsBtn" onclick="window.open('/details.html', '_blank')">View Details</button>
    </div>
</body>
</html>
"""

DETAILS_PAGE_HTML = """<!DOCTYPE html>
<html>
<head><title>Product Details</title></head>
<body style="font-family: Arial; padding: 20px;">
    <!-- Loading Spinner -->
    <div id="spinner" style="font-size: 20px; font-weight: bold; color: orange;">Loading details... Please wait.</div>

    <!-- Product Content Container (Hidden initially) -->
    <div id="productContent" style="display: none; border: 1px solid #28a745; padding: 20px; width: 300px;">
        <h1 id="productName">Wireless Headphones Pro</h1>
        <p id="productPrice">$149.99</p>
        <p id="productRating">⭐ 4.8 / 5.0</p>
    </div>

    <script>
        // Simulate asynchronous data loading (spinner disappears after 2.5 seconds)
        setTimeout(function() {
            document.getElementById('spinner').style.display = 'none';
            document.getElementById('productContent').style.display = 'block';
        }, 2500);
    </script>
</body>
</html>
"""

class CustomHTTPHandler(SimpleHTTPRequestHandler):
    """Custom HTTP handler serving simulated HTML pages."""
    def do_GET(self):
        if self.path in ['/', '/index.html']:
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(MAIN_PAGE_HTML.encode('utf-8'))
        elif self.path == '/details.html':
            self.send_response(200)
            self.send_header("Content-type", "text/html")
            self.end_headers()
            self.wfile.write(DETAILS_PAGE_HTML.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # Suppress HTTP server output logs in console

def start_local_server(port=8000):
    server = HTTPServer(('127.0.0.1', port), CustomHTTPHandler)
    server_thread = Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    return server

# ==============================================================================
# SELENIUM AUTOMATION SCRIPT
# ==============================================================================
def test_product_details_extraction():
    # 1. Start local mock web server
    server = start_local_server(port=8000)
    print("✓ Local test server started at http://127.0.0.1:8000")

    driver = webdriver.Chrome()
    driver.maximize_window()
    wait = WebDriverWait(driver, 10)

    try:
        # Step 1: Open the original webpage
        original_url = "http://127.0.0.1:8000"  # Replace with actual target URL in real tests
        driver.get(original_url)
        
        # Save original window handle
        original_window = driver.current_window_handle
        print(f"Original Window Handle: {original_window}")

        # Step 2: Click the 'View Details' button
        view_details_btn = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'View Details') or @id='viewDetailsBtn']"))
        )
        view_details_btn.click()
        print("✓ Clicked 'View Details' button")

        # Step 3: Wait for new tab/window to open and switch to it
        wait.until(EC.number_of_windows_to_be(2))
        for window_handle in driver.window_handles:
            if window_handle != original_window:
                driver.switch_to.window(window_handle)
                break
        print(f"✓ Switched to new tab: {driver.current_window_handle}")

        # Step 4: Wait until the loading spinner disappears
        # EC.invisibility_of_element_located safely waits until spinner is hidden or removed from DOM
        spinner_locator = (By.XPATH, "//*[@id='spinner' or contains(@class, 'spinner') or contains(@class, 'loader')]")
        wait.until(EC.invisibility_of_element_located(spinner_locator))
        print("✓ Loading spinner disappeared")

        # Step 5: Extract Product Name, Price, and Rating
        product_name_elem = wait.until(
            EC.visibility_of_element_located((By.XPATH, "//*[@id='productName' or contains(@class, 'title') or contains(@class, 'product-name')]"))
        )
        product_price_elem = driver.find_element(
            By.XPATH, "//*[@id='productPrice' or contains(@class, 'price') or contains(@class, 'product-price')]"
        )
        product_rating_elem = driver.find_element(
            By.XPATH, "//*[@id='productRating' or contains(@class, 'rating') or contains(@class, 'product-rating')]"
        )

        name = product_name_elem.text.strip()
        price = product_price_elem.text.strip()
        rating = product_rating_elem.text.strip()

        print("\n--- Extracted Product Details ---")
        print(f"Product Name  : {name}")
        print(f"Product Price : {price}")
        print(f"Product Rating: {rating}")
        print("---------------------------------\n")

        # Step 6: Close new tab and switch back to original window
        driver.close()
        driver.switch_to.window(original_window)
        print("✓ Closed new tab and returned to original window")

    except Exception as e:
        print(f"\n❌ Error encountered: {e}")
        # Step 7: Take a screenshot if any step or element fails
        screenshot_filename = "element_not_found_error.png"
        driver.save_screenshot(screenshot_filename)
        print(f"📸 Screenshot captured and saved as: {os.path.abspath(screenshot_filename)}")

    finally:
        # Clean up driver and shutdown local server
        time.sleep(2)
        driver.quit()
        server.shutdown()
        print("✓ Test finished cleanly.")

if __name__ == "__main__":
    test_product_details_extraction()