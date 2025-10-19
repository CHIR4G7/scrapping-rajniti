#!/usr/bin/env python3
"""
Simple Dropdown Values Extractor

This script just extracts all the values from each dropdown menu
and saves them in a simple format for copy-pasting.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

def start_driver():
    opts = webdriver.ChromeOptions()
    opts.add_argument("--start-maximized")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)
    return driver

def get_all_dropdown_values():
    print("Getting all dropdown values from Election Commission website...")
    
    driver = start_driver()
    
    try:
        driver.get("https://affidavit.eci.gov.in/")
        
        # Wait for page to load
        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "select")))
        time.sleep(3)
        
        # Get all select elements
        selects = driver.find_elements(By.TAG_NAME, "select")
        
        dropdown_names = ["Election", "Election Type", "State", "Phase", "Constituency"]
        all_values = {}
        
        print(f"Found {len(selects)} dropdown menus\n")
        
        for i, select_element in enumerate(selects):
            dropdown_name = dropdown_names[i] if i < len(dropdown_names) else f"Dropdown_{i+1}"
            
            try:
                select_obj = Select(select_element)
                options = []
                
                for option in select_obj.options:
                    text = option.text.strip()
                    if text and not text.startswith("Select"):
                        options.append(text)
                
                all_values[dropdown_name] = options
                
                print(f"{dropdown_name} ({len(options)} options):")
                for j, opt in enumerate(options, 1):
                    print(f"  {j:2d}. {opt}")
                print()
                
            except Exception as e:
                print(f"Error reading {dropdown_name}: {e}")
        
        return all_values
        
    finally:
        driver.quit()

def save_values_to_files(all_values):
    """Save values in different formats for easy copying."""
    
    # Save as simple text file
    with open("dropdown_values.txt", "w", encoding="utf-8") as f:
        f.write("ELECTION COMMISSION DROPDOWN VALUES\n")
        f.write("=" * 50 + "\n\n")
        
        for dropdown_name, values in all_values.items():
            f.write(f"{dropdown_name.upper()} ({len(values)} options):\n")
            f.write("-" * 40 + "\n")
            for i, value in enumerate(values, 1):
                f.write(f"{i:2d}. {value}\n")
            f.write("\n")
    
    # Save as Python lists for easy copy-paste
    with open("dropdown_values_python.py", "w", encoding="utf-8") as f:
        f.write("# Election Commission Dropdown Values\n")
        f.write("# Copy and paste these lists as needed\n\n")
        
        for dropdown_name, values in all_values.items():
            var_name = dropdown_name.upper().replace(" ", "_") + "_OPTIONS"
            f.write(f"{var_name} = [\n")
            for value in values:
                f.write(f'    "{value}",\n')
            f.write("]\n\n")
    
    # Save as JSON for programmatic use
    import json
    with open("dropdown_values.json", "w", encoding="utf-8") as f:
        json.dump(all_values, f, indent=2, ensure_ascii=False)
    
    print("✓ Saved dropdown values to:")
    print("  - dropdown_values.txt (human readable)")
    print("  - dropdown_values_python.py (Python lists)")
    print("  - dropdown_values.json (JSON format)")

def main():
    print("Simple Dropdown Values Extractor")
    print("=" * 40)
    
    try:
        all_values = get_all_dropdown_values()
        
        if all_values:
            save_values_to_files(all_values)
            
            print("\nSUMMARY:")
            print("-" * 20)
            for dropdown_name, values in all_values.items():
                print(f"{dropdown_name}: {len(values)} options")
            
            print(f"\nTotal unique values across all dropdowns:")
            total = sum(len(values) for values in all_values.values())
            print(f"{total} options")
            
        else:
            print("No dropdown values found!")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
