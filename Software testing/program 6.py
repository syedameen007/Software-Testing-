import os
import tempfile
import time
from threading import Thread
from http.server import SimpleHTTPRequestHandler, HTTPServer
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ==============================================================================
# LOCAL HTML DASHBOARD SETUP
# ==============================================================================
HTML_CONTENT = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>E-Commerce Admin Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 30px; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
        th { background-color: #f4f4f4; }
        .badge { background: #d4edda; color: #155724; padding: 4px 8px; border-radius: 4px; }
        #modal { display: none; position: fixed; top: 20%; left: 30%; background: #fff; padding: 20px; border: 2px solid #333; box-shadow: 0 4px 8px rgba(0,0,0,0.2); }
        .alert-success { color: green; font-weight: bold; margin-top: 15px; display: none; }
    </style>
</head>
<body>
    <h2>Admin Product Dashboard</h2>
    <input type="search" id="searchInput" placeholder="Search products..." onkeyup="filterTable()">

    <table id="productTable">
        <thead>
            <tr>
                <th>Product Name</th>
                <th>Price</th>
                <th>Stock Status</th>
                <th>Action</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td>Wireless Mouse</td>
                <td>$19.99</td>
                <td><span class="badge">In Stock</span></td>
                <td><button class="edit-btn" onclick="openEdit('Wireless Mouse', '19.99')">Edit</button></td>
            </tr>
            <tr>
                <td>Mechanical Keyboard</td>
                <td>$89.99</td>
                <td><span class="badge">In Stock</span></td>
                <td><button class="edit-btn" onclick="openEdit('Mechanical Keyboard', '89.99')">Edit</button></td>
            </tr>
        </tbody>
    </table>

    <div id="modal">
        <h3>Edit Product</h3>
        <label for="price">Price ($): </label>
        <input type="text" id="price" name="price">
        <button type="submit" onclick="saveProduct()">Save</button>
    </div>

    <div id="successToast" class="alert-success">Updated successfully!</div>

    <script>
        function filterTable() {
            let input = document.getElementById("searchInput").value.toLowerCase();
            let rows = document.querySelectorAll("#productTable tbody tr");
            rows.forEach(row => {
                let name = row.cells[0].innerText.toLowerCase();
                row.style.display = name.includes(input) ? "" : "none";
            });
        }
        function openEdit(name, price) {
            document.getElementById("modal").style.display = "block";
            document.getElementById("price").value = price;
        }
        function saveProduct() {
            document.getElementById("modal").style.display = "none";
            document.getElementById("successToast").style.display = "block";
        }
    </script>
</body>
</html>
"""

class QuietServerHandler(SimpleHTTPRequestHandler):
    """Suppress server output logs in console during test run."""
    def log_message(self, format, *args):
        pass

def start_local_server(temp_dir, port=8000):
    """Starts a local HTTP web server pointing to the temporary directory."""
    os.chdir(temp_dir)
    server = HTTPServer(('127.0.0.1', port), QuietServerHandler)
    server_thread = Thread(target=server.serve_forever)
    server_thread.daemon = True
    server_thread.start()
    return server

# ==============================================================================
# SELENIUM TEST SUITE
# ==============================================================================
def test_update_product_price():
    # 1. Create local temporary web directory and start HTTP server
    temp_dir = tempfile.mkdtemp()
    html_path = os.path.join(temp_dir, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(HTML_CONTENT)

    server = start_local_server(temp_dir, port=8000)
    print("✓ Local test server started at http://127.0.0.1:8000")

    # Initialize Chrome WebDriver
    driver = webdriver.Chrome()
    driver.maximize_window()

    # Explicit wait configuration (10 seconds timeout)
    wait = WebDriverWait(driver, 10)

    try:
        # 1. Open Webpage
        driver.get("http://127.0.0.1:8000")

        # 2. Search for "wireless mouse"
        search_input = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "input[type='search'], input[placeholder*='Search']"))
        )
        search_input.clear()
        search_input.send_keys("wireless mouse")

        # 3. Locate Target Product Row
        target_row_xpath = "//tr[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'wireless mouse')]"
        target_row = wait.until(EC.presence_of_element_located((By.XPATH, target_row_xpath)))

        # 4. Verify Stock Status is "In Stock" (uses .//td[contains(., ...)] to handle nested <span> elements)
        stock_status_element = target_row.find_element(By.XPATH, ".//td[contains(., 'In Stock')]")
        assert stock_status_element.is_displayed(), "Verification Failed: Stock status is not 'In Stock'!"
        print("✓ Stock Status verified: 'In Stock'")

        # 5. Click the corresponding Edit button inside the matched row
        edit_button = target_row.find_element(
            By.XPATH, ".//button[contains(text(), 'Edit') or contains(@class, 'edit')]"
        )
        edit_button.click()

        # 6. Wait until Edit Form fully loads
        price_field = wait.until(
            EC.element_to_be_clickable((By.XPATH, "//input[@name='price' or @id='price']"))
        )

        # 7. Update Price to 29.99
        price_field.send_keys(Keys.CONTROL + "a")
        price_field.send_keys(Keys.BACKSPACE)
        price_field.send_keys("29.99")

        # 8. Save Changes
        save_button = driver.find_element(
            By.XPATH, "//button[@type='submit' or contains(text(), 'Save') or contains(text(), 'Update')]"
        )
        save_button.click()

        # 9. Verify Success Message appears
        success_toast = wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//*[contains(text(), 'Updated') or contains(text(), 'Success') or contains(@class, 'alert-success')]")
            )
        )
        assert success_toast.is_displayed(), "Verification Failed: Success message was not displayed!"
        print(f"✓ Success message displayed: '{success_toast.text.strip()}'")

    finally:
        # Tear down driver and shutdown server
        time.sleep(2)
        driver.quit()
        server.shutdown()
        print("✓ Test completed successfully and server shut down.")


if __name__ == "__main__":
    test_update_product_price()