#!/usr/bin/env python3
"""
Dropdown Menu Scraper for Election Commission Website

This script scrapes all available options from each dropdown menu on the 
Election Commission candidate affidavit website and stores them in JSON and CSV formats.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import json
import csv
import time
import os
from datetime import datetime

URL = "https://affidavit.eci.gov.in/"

def start_driver(headless=True):
    """Start Chrome driver with options."""
    opts = webdriver.ChromeOptions()
    if headless:
        opts.add_argument("--headless=new")
    opts.add_argument("--start-maximized")
    opts.add_argument("--disable-logging")
    opts.add_argument("--log-level=3")
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)
    return driver

def wait_for_element(driver, by, locator, timeout=20):
    """Wait for element to be present."""
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((by, locator)))

def scrape_dropdown_options(driver):
    """
    Scrape all options from each dropdown menu on the page.
    Returns a dictionary with dropdown labels and their options.
    """
    print("Starting dropdown options scraping...")
    
    # Wait for page to load
    wait_for_element(driver, By.TAG_NAME, "select")
    
    dropdown_data = {
        'scraped_at': datetime.now().isoformat(),
        'url': URL,
        'dropdowns': {}
    }
    
    # Find all select elements
    select_elements = driver.find_elements(By.TAG_NAME, "select")
    print(f"Found {len(select_elements)} dropdown menus")
    
    dropdown_labels = [
        "Election",
        "Election Type", 
        "State",
        "Phase",
        "Constituency"
    ]
    
    for i, select_element in enumerate(select_elements):
        try:
            label = dropdown_labels[i] if i < len(dropdown_labels) else f"Dropdown_{i+1}"
            print(f"\nScraping {label}...")
            
            select_obj = Select(select_element)
            options = []
            
            for option in select_obj.options:
                option_text = option.text.strip()
                option_value = option.get_attribute('value')
                
                if option_text and option_text not in ["Select Election Type", "Select State", "Select Phase", "Select Constituency"]:
                    options.append({
                        'text': option_text,
                        'value': option_value
                    })
            
            dropdown_data['dropdowns'][label] = {
                'total_options': len(options),
                'options': options
            }
            
            print(f"  Found {len(options)} options in {label}")
            
            # Show first few options as preview
            for j, opt in enumerate(options[:3]):
                print(f"    {j+1}. {opt['text']}")
            if len(options) > 3:
                print(f"    ... and {len(options) - 3} more")
                
        except Exception as e:
            print(f"Error scraping dropdown {i+1}: {e}")
            continue
    
    return dropdown_data

def scrape_dependent_options(driver):
    """
    Scrape options that depend on previous selections (like State -> Phase -> Constituency).
    This requires selecting different values and seeing what options become available.
    """
    print("\n" + "="*60)
    print("SCRAPING DEPENDENT OPTIONS")
    print("="*60)
    
    dependent_data = {}
    
    try:
        # Get initial state options
        select_elements = driver.find_elements(By.TAG_NAME, "select")
        if len(select_elements) >= 3:  # State dropdown is usually 3rd
            state_select = Select(select_elements[2])
            state_options = [opt.text.strip() for opt in state_select.options if opt.text.strip() and opt.text.strip() != "Select State"]
            
            print(f"Found {len(state_options)} states to check")
            
            # Sample a few states to get their dependent options
            sample_states = state_options[:5]  # Take first 5 states as sample
            
            for state in sample_states:
                print(f"\nChecking dependent options for: {state}")
                dependent_data[state] = {}
                
                try:
                    # Select the state
                    state_select.select_by_visible_text(state)
                    time.sleep(2)  # Wait for dependent dropdowns to load
                    
                    # Check phase options
                    select_elements = driver.find_elements(By.TAG_NAME, "select")
                    if len(select_elements) >= 4:  # Phase dropdown
                        phase_select = Select(select_elements[3])
                        phase_options = [opt.text.strip() for opt in phase_select.options if opt.text.strip() and opt.text.strip() != "Select Phase"]
                        dependent_data[state]['phases'] = phase_options
                        print(f"  Phases: {phase_options}")
                        
                        # Check constituency options for first phase
                        if phase_options:
                            try:
                                phase_select.select_by_visible_text(phase_options[0])
                                time.sleep(2)
                                
                                if len(select_elements) >= 5:  # Constituency dropdown
                                    constituency_select = Select(select_elements[4])
                                    constituency_options = [opt.text.strip() for opt in constituency_select.options if opt.text.strip() and opt.text.strip() != "Select Constituency"]
                                    dependent_data[state]['constituencies'] = constituency_options[:10]  # Limit to first 10
                                    print(f"  Sample constituencies: {constituency_options[:5]}")
                            except Exception as e:
                                print(f"  Error getting constituencies: {e}")
                    
                except Exception as e:
                    print(f"  Error processing {state}: {e}")
                    continue
    
    except Exception as e:
        print(f"Error in dependent options scraping: {e}")
    
    return dependent_data

def save_data(dropdown_data, dependent_data):
    """Save scraped data to multiple formats."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create data directory
    data_dir = "scraped_data"
    os.makedirs(data_dir, exist_ok=True)
    
    # Save complete data as JSON
    json_file = f"{data_dir}/dropdown_options_{timestamp}.json"
    complete_data = {
        'basic_dropdowns': dropdown_data,
        'dependent_options': dependent_data
    }
    
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(complete_data, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Complete data saved to: {json_file}")
    
    # Save basic options as CSV for easy viewing
    csv_file = f"{data_dir}/dropdown_options_{timestamp}.csv"
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['Dropdown', 'Option_Text', 'Option_Value'])
        
        for dropdown_name, dropdown_info in dropdown_data['dropdowns'].items():
            for option in dropdown_info['options']:
                writer.writerow([dropdown_name, option['text'], option['value']])
    
    print(f"✓ CSV data saved to: {csv_file}")
    
    # Save filter combinations template
    template_file = f"{data_dir}/filter_combinations_template_{timestamp}.json"
    template = create_filter_template(dropdown_data)
    
    with open(template_file, 'w', encoding='utf-8') as f:
        json.dump(template, f, indent=2, ensure_ascii=False)
    print(f"✓ Filter template saved to: {template_file}")
    
    return json_file, csv_file, template_file

def create_filter_template(dropdown_data):
    """Create a template for filter combinations."""
    template = {
        "description": "Template for creating filter combinations",
        "instructions": "Copy and modify the combinations below, or create new ones",
        "example_combinations": [],
        "available_options": {}
    }
    
    # Add available options for reference
    for dropdown_name, dropdown_info in dropdown_data['dropdowns'].items():
        template['available_options'][dropdown_name] = [opt['text'] for opt in dropdown_info['options']]
    
    # Create example combinations
    if 'Election' in dropdown_data['dropdowns'] and dropdown_data['dropdowns']['Election']['options']:
        elections = [opt['text'] for opt in dropdown_data['dropdowns']['Election']['options'][:3]]
        
        for election in elections:
            example = {
                "name": f"Example: {election}",
                "filters": {
                    "election": election,
                    "election_type": "AC - GENERAL",
                    "state": "Bihar",
                    "phase": "1",
                    "constituency": "AGIAON"
                },
                "enabled": False,
                "description": f"Example combination for {election}"
            }
            template['example_combinations'].append(example)
    
    return template

def main():
    """Main function to scrape dropdown options."""
    print("Election Commission Dropdown Scraper")
    print("=" * 50)
    
    driver = start_driver(headless=True)
    
    try:
        print(f"Navigating to: {URL}")
        driver.get(URL)
        
        # Wait for page to load
        time.sleep(3)
        
        # Scrape basic dropdown options
        dropdown_data = scrape_dropdown_options(driver)
        
        # Scrape dependent options (state-dependent phases/constituencies)
        dependent_data = scrape_dependent_options(driver)
        
        # Save all data
        json_file, csv_file, template_file = save_data(dropdown_data, dependent_data)
        
        # Print summary
        print("\n" + "="*60)
        print("SCRAPING SUMMARY")
        print("="*60)
        
        for dropdown_name, dropdown_info in dropdown_data['dropdowns'].items():
            print(f"{dropdown_name}: {dropdown_info['total_options']} options")
        
        print(f"\nDependent options sampled for {len(dependent_data)} states")
        
        print(f"\nFiles created:")
        print(f"  📊 JSON: {json_file}")
        print(f"  📝 CSV: {csv_file}")
        print(f"  🔧 Template: {template_file}")
        
        print(f"\n🎯 Next steps:")
        print(f"  1. Review the CSV file for available options")
        print(f"  2. Edit the template file to create your filter combinations")
        print(f"  3. Use the filter combination generator script")
        
    except Exception as e:
        print(f"Error during scraping: {e}")
    
    finally:
        driver.quit()
        print("\nScraping completed!")

if __name__ == "__main__":
    main()
