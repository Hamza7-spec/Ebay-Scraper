# ebay_scraper.py
import os
import csv
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "https://www.ebay.com/"

class EbayBrowser(webdriver.Chrome):
    def __init__(self, driver_path="C:/SeleniumDrivers", teardown=False):
        os.environ["PATH"] += ";" + driver_path
        self.teardown = teardown
        super().__init__()
        self.implicitly_wait(6)
        self.maximize_window()
        self.wait = WebDriverWait(self, 12)
        
    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.teardown:
            self.quit()

class EbayScraper:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, 12)

    def open_home(self):
        self.driver.get(BASE_URL)

    def search_product(self, query):
        search_box = self.wait.until(EC.element_to_be_clickable((By.ID, "gh-ac")))
        search_box.clear()
        search_box.send_keys(query)
        search_box.send_keys(Keys.ENTER)

    def apply_price_filter(self, min_price, max_price):
        min_box = self.wait.until(EC.element_to_be_clickable((By.NAME, "_udlo")))
        max_box = self.driver.find_element(By.NAME, "_udhi")
        min_box.clear(); min_box.send_keys(str(min_price))
        max_box.clear(); max_box.send_keys(str(max_price))
        submit_btn = self.driver.find_element(By.ID, "e1-30")  # adapt selector
        submit_btn.click()

    def scrape_current_page(self):
        items = self.driver.find_elements(By.CSS_SELECTOR, "li.s-item")
        data = []
        for item in items:
            try:
                name = item.find_element(By.CSS_SELECTOR, "h3.s-item__title").text
            except:
                name = None
            try:
                price = item.find_element(By.CSS_SELECTOR, "span.s-item__price").text
            except:
                price = None
            try:
                link = item.find_element(By.CSS_SELECTOR, "a.s-item__link").get_attribute("href")
            except:
                link = None
            data.append({"name": name, "price": price, "link": link})
        return data

    def go_through_pages(self, max_pages=5):
        all_data = []
        page = 1
        while True:
            print(f"Scraping page {page}")
            all_data.extend(self.scrape_current_page())
            if page >= max_pages:
                break
            try:
                next_btn = self.driver.find_element(By.CSS_SELECTOR, "a[aria-label='Next page']")
                next_btn.click()
                time.sleep(1)
                page += 1
            except:
                break
        return all_data

    def export_csv(self, data, filename="ebay_products.csv"):
        if not data:
            print("No data to write.")
            return
        keys = data[0].keys()
        with open(filename, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(data)
        print(f"Wrote {len(data)} rows to {filename}")
