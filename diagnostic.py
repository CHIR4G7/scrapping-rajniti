#!/usr/bin/env python3
"""
Diagnostic script to inspect the Election Commission website structure
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

def inspect_page():
    # Setup driver
    opts = webdriver.ChromeOptions()
    opts.add_argument("--start-maximized")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)
    
    try:
        print("Opening Election Commission website...")
        driver.get("https://affidavit.eci.gov.in/")
        
        # Wait for page to load
        time.sleep(5)
        
        print("\n=== PAGE TITLE ===")
        print(f"Title: {driver.title}")
        
        print("\n=== LOOKING FOR ELECTION ELEMENTS ===")
        
        # Try to find any elements containing "Assembly" or "Election"
        assembly_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Assembly') or contains(text(), 'Election')]")
        print(f"Found {len(assembly_elements)} elements containing 'Assembly' or 'Election':")
        
        for i, elem in enumerate(assembly_elements[:10]):  # Show first 10
            try:
                text = elem.text.strip()
                tag = elem.tag_name
                classes = elem.get_attribute('class') or 'no-class'
                print(f"  {i+1}. <{tag}> class='{classes}': '{text}'")
            except Exception as e:
                print(f"  {i+1}. Error reading element: {e}")
        
        print("\n=== LOOKING FOR DROPDOWN/SELECT ELEMENTS ===")
        
        # Look for select elements
        selects = driver.find_elements(By.TAG_NAME, "select")
        print(f"Found {len(selects)} <select> elements")
        
        # Look for common dropdown patterns
        dropdown_patterns = [
            "//*[contains(@class, 'select')]",
            "//*[contains(@class, 'dropdown')]",
            "//*[contains(@role, 'combobox')]",
            "//*[contains(@class, 'mat-select')]",
            "//*[contains(@class, 'ng-select')]"
        ]
        
        for pattern in dropdown_patterns:
            elements = driver.find_elements(By.XPATH, pattern)
            if elements:
                print(f"Found {len(elements)} elements matching: {pattern}")
        
        print("\n=== LOOKING FOR LABELS ===")
        
        # Look for label-like text
        label_texts = ["Select Election", "Election Type", "Select State", "State", "Phase", "Constituency"]
        
        for label_text in label_texts:
            elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{label_text}')]")
            if elements:
                print(f"Found elements containing '{label_text}':")
                for elem in elements:
                    try:
                        print(f"  - <{elem.tag_name}>: '{elem.text.strip()}'")
                    except:
                        print(f"  - <{elem.tag_name}>: [unable to read text]")
        
        print("\n=== PAGE SOURCE SAMPLE ===")
        page_source = driver.page_source
        print(f"Page source length: {len(page_source)} characters")
        
        # Look for specific keywords in the source
        keywords = ["Assembly", "Election", "Bihar", "select", "dropdown"]
        for keyword in keywords:
            count = page_source.lower().count(keyword.lower())
            print(f"'{keyword}' appears {count} times in page source")
        
        print("\n=== WAITING FOR USER INSPECTION ===")
        print("Browser will stay open for 30 seconds for manual inspection...")
        time.sleep(30)
        
    finally:
        driver.quit()
        print("Browser closed.")

if __name__ == "__main__":
    inspect_page()
