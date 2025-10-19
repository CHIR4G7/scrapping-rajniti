from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException, ElementNotInteractableException
import time

URL = "https://affidavit.eci.gov.in/"

# ---- values to choose ----
ELECTION_TEXT = "General Election 2024"
ELECTION_TYPE_TEXT = "PC - GENERAL"      # or "AC - BYE"
STATE_TEXT = "Uttar Pradesh"
PHASE_TEXT = "7"            # e.g., "Phase 1" (set to string or leave None)
CONSTITUENCY_TEXT = "Varanasi"     # e.g., "BANKIPUR" (set to string or leave None)

def start_driver(headless=False):
    opts = webdriver.ChromeOptions()
    if headless:
        opts.add_argument("--headless=new")
    opts.add_argument("--start-maximized")
    
    # Create service object with the ChromeDriver path
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=opts)
    return driver

def wait(driver, by, locator, timeout=20):
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((by, locator)))

def wait_clickable(driver, by, locator, timeout=20):
    return WebDriverWait(driver, timeout).until(EC.element_to_be_clickable((by, locator)))

def extract_candidate_urls(driver):
    """
    Extract all 'View More' button URLs from the loaded candidate results.
    Returns a list of URLs for detailed candidate information.
    """
    candidate_urls = []
    
    print("\n" + "="*50)
    print("EXTRACTING CANDIDATE 'VIEW MORE' URLS")
    print("="*50)
    
    # Multiple strategies to find "View More" buttons/links
    view_more_selectors = [
        # Common patterns for "View More" buttons/links
        "//a[contains(text(), 'View More') or contains(text(), 'View Details') or contains(text(), 'Details')]",
        "//button[contains(text(), 'View More') or contains(text(), 'View Details')]",
        "//a[contains(@title, 'View More') or contains(@title, 'View Details')]",
        "//a[contains(@class, 'view-more') or contains(@class, 'details')]",
        # Look for links in candidate rows/cards
        "//tr[position()>1]//a[contains(@href, 'candidate') or contains(@href, 'detail')]",
        "//div[contains(@class, 'candidate')]//a[contains(@href, 'http')]",
        # Generic link patterns
        "//a[contains(@href, 'affidavit') or contains(@href, 'candidate')]",
        "//a[@href and (contains(text(), 'View') or contains(text(), 'More') or contains(text(), 'Detail'))]"
    ]
    
    for i, selector in enumerate(view_more_selectors):
        try:
            print(f"Trying selector {i+1}: {selector}")
            elements = driver.find_elements(By.XPATH, selector)
            
            if elements:
                print(f"  Found {len(elements)} elements with this selector")
                
                for j, element in enumerate(elements):
                    try:
                        # Get the URL from href attribute or onclick
                        url = None
                        
                        # Try href attribute first
                        if element.get_attribute('href'):
                            url = element.get_attribute('href')
                        
                        # Try onclick attribute if no href
                        elif element.get_attribute('onclick'):
                            onclick = element.get_attribute('onclick')
                            # Extract URL from onclick if it contains one
                            import re
                            url_match = re.search(r'["\']([^"\']*\.php[^"\']*)["\']', onclick)
                            if url_match:
                                url = url_match.group(1)
                                # Make it absolute if it's relative
                                if url.startswith('/') or not url.startswith('http'):
                                    base_url = "https://affidavit.eci.gov.in"
                                    url = base_url + url if url.startswith('/') else base_url + '/' + url
                        
                        if url and url not in candidate_urls:
                            candidate_urls.append(url)
                            
                            # Try to get candidate name for better identification
                            candidate_name = "Unknown"
                            try:
                                # Look for candidate name in nearby elements
                                parent = element.find_element(By.XPATH, "./../..")
                                name_candidates = parent.find_elements(By.XPATH, ".//*[contains(@class, 'name') or contains(@class, 'candidate')]")
                                if name_candidates:
                                    candidate_name = name_candidates[0].text.strip()
                                elif parent.text:
                                    # Use first non-empty line as name
                                    lines = [line.strip() for line in parent.text.split('\n') if line.strip()]
                                    if lines:
                                        candidate_name = lines[0]
                            except:
                                pass
                            
                            print(f"  ✓ URL {len(candidate_urls)}: {candidate_name}")
                            print(f"    {url}")
                            
                    except Exception as e:
                        print(f"  Error processing element {j+1}: {e}")
                        continue
                
                # If we found URLs with this selector, we can break
                if candidate_urls:
                    print(f"Successfully found URLs using selector {i+1}")
                    break
                    
        except Exception as e:
            print(f"  Error with selector {i+1}: {e}")
            continue
    
    return candidate_urls

def extract_all_candidate_data(driver):
    """
    Extract comprehensive candidate data including names, URLs, and other details.
    """
    candidates_data = []
    
    print("\n" + "="*50)
    print("EXTRACTING COMPLETE CANDIDATE DATA")
    print("="*50)
    
    try:
        # Find candidate containers (rows or cards)
        candidate_containers = []
        
        # Try different container patterns
        container_selectors = [
            "//tr[position()>1 and .//a]",  # Table rows with links
            "//div[contains(@class, 'candidate-card') or contains(@class, 'result-item')]",
            "//div[contains(@class, 'card') and .//a]",
            "//tbody//tr[.//a]"
        ]
        
        for selector in container_selectors:
            containers = driver.find_elements(By.XPATH, selector)
            if containers:
                candidate_containers = containers
                print(f"Found {len(containers)} candidate containers using: {selector}")
                break
        
        if not candidate_containers:
            print("No candidate containers found, trying alternative approach...")
            # Fallback: find all links that might be candidate-related
            candidate_containers = driver.find_elements(By.XPATH, "//a[contains(@href, 'candidate') or contains(@href, 'affidavit') or contains(text(), 'View')]")
        
        for i, container in enumerate(candidate_containers):
            try:
                candidate_info = {
                    'index': i + 1,
                    'name': 'Unknown',
                    'party': 'Unknown',
                    'constituency': 'Unknown',
                    'view_more_url': None
                }
                
                # Extract candidate name
                try:
                    name_selectors = [
                        ".//td[1]",  # First column in table
                        ".//*[contains(@class, 'name')]",
                        ".//strong",
                        ".//b"
                    ]
                    
                    for name_sel in name_selectors:
                        name_elem = container.find_elements(By.XPATH, name_sel)
                        if name_elem and name_elem[0].text.strip():
                            candidate_info['name'] = name_elem[0].text.strip()
                            break
                    
                    # If still unknown, use container text
                    if candidate_info['name'] == 'Unknown' and container.text:
                        lines = [line.strip() for line in container.text.split('\n') if line.strip()]
                        if lines:
                            candidate_info['name'] = lines[0]
                            
                except Exception:
                    pass
                
                # Extract View More URL
                try:
                    link_elem = container.find_element(By.XPATH, ".//a[@href]")
                    url = link_elem.get_attribute('href')
                    if url:
                        candidate_info['view_more_url'] = url
                except Exception:
                    # If container itself is a link
                    if container.tag_name == 'a':
                        url = container.get_attribute('href')
                        if url:
                            candidate_info['view_more_url'] = url
                
                # Only add if we have a valid URL
                if candidate_info['view_more_url']:
                    candidates_data.append(candidate_info)
                    print(f"Candidate {i+1}: {candidate_info['name']}")
                    print(f"  URL: {candidate_info['view_more_url']}")
                
            except Exception as e:
                print(f"Error processing candidate {i+1}: {e}")
                continue
    
    except Exception as e:
        print(f"Error in extract_all_candidate_data: {e}")
    
    return candidates_data
    

def try_select_native(select_el, text):
    try:
        Select(select_el).select_by_visible_text(text)
        return True
    except Exception:
        return False

def click_option_in_custom_dropdown(driver, container, visible_text):
    """
    Works for many custom dropdowns: click to open, then click the option by text.
    Adjusts for different libraries by trying common patterns.
    """
    # open dropdown
    try:
        container.click()
    except ElementNotInteractableException:
        driver.execute_script("arguments[0].click();", container)

    # common option xpaths
    xpaths = [
        f".//li[normalize-space()='{visible_text}']",
        f".//div[contains(@class,'option') and normalize-space()='{visible_text}']",
        f"//div[@role='option' and normalize-space()='{visible_text}']",
        f"//span[normalize-space()='{visible_text}']",
        f"//mat-option//span[normalize-space()='{visible_text}']",
    ]
    for xp in xpaths:
        try:
            opt = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xp)))
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", opt)
            opt.click()
            return True
        except TimeoutException:
            continue
    raise TimeoutException(f"Could not find option: {visible_text}")

def select_by_label_text(driver, label_text, value_text):
    """
    Finds a dropdown by the nearby label text and selects value_text.
    Since the site uses standard select elements, we'll find them directly.
    """
    print(f"  Looking for select element to choose: '{value_text}'")
    
    try:
        # Find all select elements
        selects = driver.find_elements(By.TAG_NAME, "select")
        print(f"  Found {len(selects)} select elements")
        
        for i, select_el in enumerate(selects):
            try:
                select_obj = Select(select_el)
                # Check if this select has our desired option
                option_texts = [opt.text for opt in select_obj.options]
                print(f"  Select {i+1} options: {option_texts[:5]}...")  # Show first 5 options
                
                if value_text in option_texts:
                    select_obj.select_by_visible_text(value_text)
                    print(f"  Successfully selected '{value_text}' in select {i+1}")
                    return
                    
            except Exception as e:
                print(f"  Error with select {i+1}: {e}")
                continue
        
        print(f"  ERROR: Could not find '{value_text}' in any select element")
        raise Exception(f"Could not select '{value_text}' for '{label_text}'")
        
    except Exception as e:
        print(f"  ERROR in select_by_label_text: {e}")
        raise Exception(f"Could not select '{value_text}' for '{label_text}' – {e}")

def main():
    print("Starting web scraper...")
    driver = start_driver(headless=False)
    print("Browser opened, navigating to URL...")
    driver.get(URL)

    # Basic page ready check (wait for the filter strip to appear)
    try:
        print("Waiting for page to load...")
        wait(driver, By.XPATH, "//*[contains(., 'Candidate Affidavit Management') or contains(., 'Select Election Type')]", 25)
        print("Page loaded successfully!")
    except TimeoutException:
        print("ERROR: Page didn't load expected elements in time.")
        driver.quit()
        raise RuntimeError("Page didn't load expected elements in time.")

    try:
        # Select Election (this is actually a SELECT dropdown, not buttons)
        try:
            print(f"Looking for election: '{ELECTION_TEXT}'")
            # Find the first select element and select the election
            election_select = wait(driver, By.TAG_NAME, "select")
            select_obj = Select(election_select)
            select_obj.select_by_visible_text(ELECTION_TEXT)
            print("Election selected successfully!")
        except Exception as e:
            print(f"ERROR: Could not select election: {e}")
            print("Available options:")
            try:
                select_obj = Select(driver.find_element(By.TAG_NAME, "select"))
                for option in select_obj.options:
                    print(f"  - '{option.text}'")
            except:
                pass
            driver.quit()
            raise RuntimeError(f"Could not find election item: {ELECTION_TEXT}")

        # Select Election Type
        print(f"Selecting election type: '{ELECTION_TYPE_TEXT}'")
        select_by_label_text(driver, "Select Election Type", ELECTION_TYPE_TEXT)
        print("Election type selected!")

        # Select State
        print(f"Selecting state: '{STATE_TEXT}'")
        select_by_label_text(driver, "Select State", STATE_TEXT)
        print("State selected!")

        # Optional: Phase
        if PHASE_TEXT:
            # Wait a bit if state selection triggers async loading
            print(f"Selecting phase: '{PHASE_TEXT}'")
            time.sleep(1.0)
            select_by_label_text(driver, "Select Phase", PHASE_TEXT)
            print("Phase selected!")

        # Optional: Constituency
        if CONSTITUENCY_TEXT:
            print(f"Selecting constituency: '{CONSTITUENCY_TEXT}'")
            time.sleep(1.0)
            select_by_label_text(driver, "Select Constituency", CONSTITUENCY_TEXT)
            print("Constituency selected!")

        # Apply filters and extract URLs
        candidate_urls = apply_filters_and_extract_urls(driver)
        
        # Process the extracted URLs
        if candidate_urls:
            print(f"\n🎉 SUCCESS! Extracted {len(candidate_urls)} candidate URLs")
            print("You can now process these URLs to get detailed candidate information.")
            
            # Example: Save URLs to a file
            try:
                with open('candidate_urls.txt', 'w') as f:
                    for i, url in enumerate(candidate_urls, 1):
                        f.write(f"{i}. {url}\n")
                print("✓ URLs saved to 'candidate_urls.txt'")
            except Exception as e:
                print(f"Could not save URLs to file: {e}")
        else:
            print("No candidate URLs found. Check if filters returned any results.")
            
    except Exception as e:
        print(f"Error during scraping: {e}")
    finally:
        # keep browser open briefly for visual check
        print("\nKeeping browser open for 5 seconds for visual inspection...")
        time.sleep(5)
        driver.quit()
        print("Browser closed.")

def apply_filters_and_extract_urls(driver):
    """
    Apply the filter button and extract candidate URLs from the results.
    """
    # Optional: click Filter if present
    try:
        filter_btn = driver.find_element(By.XPATH, "//*[normalize-space()='Filter' or contains(@class,'filter')]")
        print("Found Filter button, clicking...")
        driver.execute_script("arguments[0].click();", filter_btn)
        print("Filter button clicked!")
    except Exception as e:
        print(f"No Filter button found or couldn't click: {e}")

    # Wait for filtered results to load - multiple strategies
    print("Waiting for filtered results to load...")
    
    # Strategy 1: Wait for loading indicators to disappear
    try:
        # Wait for any loading spinners/indicators to disappear
        loading_indicators = [
            "//*[contains(@class, 'loading') or contains(@class, 'spinner')]",
            "//*[contains(text(), 'Loading') or contains(text(), 'Please wait')]"
        ]
        for indicator in loading_indicators:
            try:
                WebDriverWait(driver, 5).until_not(
                    EC.presence_of_element_located((By.XPATH, indicator))
                )
                print("Loading indicator disappeared")
            except TimeoutException:
                pass  # No loading indicator found, which is fine
    except Exception:
        pass

    # Strategy 2: Wait for specific result elements to appear
    result_found = False
    wait_strategies = [
        # Common result indicators
        "//*[contains(., 'List of Candidates')]",
        "//*[contains(., 'Showing 1 to') or contains(., 'Showing') and contains(., 'entries')]",
        "//*[contains(., 'Total') and contains(., 'records')]",
        "//*[contains(@class, 'result') or contains(@class, 'candidate')]",
        # Table or card containers
        "//table[contains(@class, 'table') or contains(@class, 'data')]",
        "//div[contains(@class, 'card') or contains(@class, 'result')]",
        # Data rows
        "//tr[position()>1]",  # Table rows beyond header
        "//div[contains(@class, 'row') and contains(@class, 'data')]"
    ]
    
    for strategy in wait_strategies:
        try:
            print(f"Trying to find results with: {strategy}")
            element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, strategy))
            )
            print(f"✓ Found results using strategy: {strategy}")
            result_found = True
            break
        except TimeoutException:
            continue
    
    # Strategy 3: Wait for page content to stabilize
    if not result_found:
        print("Waiting for page content to stabilize...")
        time.sleep(2)
        
        # Check if page content changed (indicating results loaded)
        try:
            initial_content = len(driver.page_source)
            time.sleep(3)
            final_content = len(driver.page_source)
            
            if abs(final_content - initial_content) > 1000:  # Significant content change
                print("✓ Page content changed significantly - results likely loaded")
                result_found = True
            else:
                print("Page content stable - may already have results")
        except Exception:
            pass

    # Final verification and reporting
    if result_found:
        print("✓ Filters applied and results successfully loaded!")
        
        # Try to count results if possible
        try:
            # Look for result count indicators
            count_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Showing') or contains(text(), 'Total') or contains(text(), 'records') or contains(text(), 'entries')]")
            for elem in count_elements:
                if elem.text.strip():
                    print(f"Results summary: {elem.text.strip()}")
                    break
        except Exception:
            pass
            
        # Try to count visible candidate/result items
        try:
            result_items = driver.find_elements(By.XPATH, "//tr[position()>1] | //div[contains(@class,'candidate') or contains(@class,'result')]")
            if result_items:
                print(f"Found {len(result_items)} result items on current page")
        except Exception:
            pass
        
        # Extract candidate URLs
        print("\nExtracting candidate 'View More' URLs...")
        candidate_urls = extract_candidate_urls(driver)
        
        # Also extract complete candidate data
        candidates_data = extract_all_candidate_data(driver)
        
        # Print summary
        print("\n" + "="*60)
        print("EXTRACTION SUMMARY")
        print("="*60)
        print(f"Total candidate URLs found: {len(candidate_urls)}")
        print(f"Total candidate records: {len(candidates_data)}")
        
        if candidate_urls:
            print("\nAll extracted URLs:")
            for i, url in enumerate(candidate_urls, 1):
                print(f"{i:2d}. {url}")
        
        if candidates_data:
            print(f"\nCandidate details:")
            for candidate in candidates_data:
                print(f"• {candidate['name']} - {candidate['view_more_url']}")
        
        # Store URLs in a list for further processing
        all_candidate_urls = candidate_urls.copy()
        print(f"\n✓ Stored {len(all_candidate_urls)} URLs in array for processing")
        
        return all_candidate_urls
            
    else:
        print("⚠ Could not confirm that results loaded properly")
        print("This might be normal if no results match the filters")
        return []

    # Select Election (this is actually a SELECT dropdown, not buttons)
    try:
        print(f"Looking for election: '{ELECTION_TEXT}'")
        # Find the first select element and select the election
        election_select = wait(driver, By.TAG_NAME, "select")
        select_obj = Select(election_select)
        select_obj.select_by_visible_text(ELECTION_TEXT)
        print("Election selected successfully!")
    except Exception as e:
        print(f"ERROR: Could not select election: {e}")
        print("Available options:")
        try:
            select_obj = Select(driver.find_element(By.TAG_NAME, "select"))
            for option in select_obj.options:
                print(f"  - '{option.text}'")
        except:
            pass
        driver.quit()
        raise RuntimeError(f"Could not find election item: {ELECTION_TEXT}")

    # Select Election Type
    print(f"Selecting election type: '{ELECTION_TYPE_TEXT}'")
    select_by_label_text(driver, "Select Election Type", ELECTION_TYPE_TEXT)
    print("Election type selected!")

    # Select State
    print(f"Selecting state: '{STATE_TEXT}'")
    select_by_label_text(driver, "Select State", STATE_TEXT)
    print("State selected!")

    # Optional: Phase
    if PHASE_TEXT:
        # Wait a bit if state selection triggers async loading
        print(f"Selecting phase: '{PHASE_TEXT}'")
        time.sleep(1.0)
        select_by_label_text(driver, "Select Phase", PHASE_TEXT)
        print("Phase selected!")

    # Optional: Constituency
    if CONSTITUENCY_TEXT:
        print(f"Selecting constituency: '{CONSTITUENCY_TEXT}'")
        time.sleep(1.0)
        select_by_label_text(driver, "Select Constituency", CONSTITUENCY_TEXT)
        print("Constituency selected!")

    # Optional: click Filter if present
    try:
        filter_btn = driver.find_element(By.XPATH, "//*[normalize-space()='Filter' or contains(@class,'filter')]")
        print("Found Filter button, clicking...")
        driver.execute_script("arguments[0].click();", filter_btn)
        print("Filter button clicked!")
    except Exception as e:
        print(f"No Filter button found or couldn't click: {e}")

    # Wait for filtered results to load - multiple strategies
    print("Waiting for filtered results to load...")
    
    # Strategy 1: Wait for loading indicators to disappear
    try:
        # Wait for any loading spinners/indicators to disappear
        loading_indicators = [
            "//*[contains(@class, 'loading') or contains(@class, 'spinner')]",
            "//*[contains(text(), 'Loading') or contains(text(), 'Please wait')]"
        ]
        for indicator in loading_indicators:
            try:
                WebDriverWait(driver, 5).until_not(
                    EC.presence_of_element_located((By.XPATH, indicator))
                )
                print("Loading indicator disappeared")
            except TimeoutException:
                pass  # No loading indicator found, which is fine
    except Exception:
        pass

    # Strategy 2: Wait for specific result elements to appear
    result_found = False
    wait_strategies = [
        # Common result indicators
        "//*[contains(., 'List of Candidates')]",
        "//*[contains(., 'Showing 1 to') or contains(., 'Showing') and contains(., 'entries')]",
        "//*[contains(., 'Total') and contains(., 'records')]",
        "//*[contains(@class, 'result') or contains(@class, 'candidate')]",
        # Table or card containers
        "//table[contains(@class, 'table') or contains(@class, 'data')]",
        "//div[contains(@class, 'card') or contains(@class, 'result')]",
        # Data rows
        "//tr[position()>1]",  # Table rows beyond header
        "//div[contains(@class, 'row') and contains(@class, 'data')]"
    ]
    
    for strategy in wait_strategies:
        try:
            print(f"Trying to find results with: {strategy}")
            element = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, strategy))
            )
            print(f"✓ Found results using strategy: {strategy}")
            result_found = True
            break
        except TimeoutException:
            continue
    
    # Strategy 3: Wait for page content to stabilize
    if not result_found:
        print("Waiting for page content to stabilize...")
        time.sleep(2000)
        
        # Check if page content changed (indicating results loaded)
        try:
            initial_content = len(driver.page_source)
            time.sleep(3)
            final_content = len(driver.page_source)
            
            if abs(final_content - initial_content) > 1000:  # Significant content change
                print("✓ Page content changed significantly - results likely loaded")
                result_found = True
            else:
                print("Page content stable - may already have results")
        except Exception:
            pass

    # Final verification and reporting
    if result_found:
        print("✓ Filters applied and results successfully loaded!")
        
        # Try to count results if possible
        try:
            # Look for result count indicators
            count_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Showing') or contains(text(), 'Total') or contains(text(), 'records') or contains(text(), 'entries')]")
            for elem in count_elements:
                if elem.text.strip():
                    print(f"Results summary: {elem.text.strip()}")
                    break
        except Exception:
            pass
            
        # Try to count visible candidate/result items
        try:
            result_items = driver.find_elements(By.XPATH, "//tr[position()>1] | //div[contains(@class,'candidate') or contains(@class,'result')]")
            if result_items:
                print(f"Found {len(result_items)} result items on current page")
        except Exception:
            pass
        
        # Extract candidate URLs
        print("\nExtracting candidate 'View More' URLs...")
        candidate_urls = extract_candidate_urls(driver)
        
        # Also extract complete candidate data
        candidates_data = extract_all_candidate_data(driver)
        
        # Print summary
        print("\n" + "="*60)
        print("EXTRACTION SUMMARY")
        print("="*60)
        print(f"Total candidate URLs found: {len(candidate_urls)}")
        print(f"Total candidate records: {len(candidates_data)}")
        
        if candidate_urls:
            print("\nAll extracted URLs:")
            for i, url in enumerate(candidate_urls, 1):
                print(f"{i:2d}. {url}")
        
        if candidates_data:
            print(f"\nCandidate details:")
            for candidate in candidates_data:
                print(f"• {candidate['name']} - {candidate['view_more_url']}")
        
        # Store URLs in a list for further processing
        all_candidate_urls = candidate_urls.copy()
        print(f"\n✓ Stored {len(all_candidate_urls)} URLs in array for processing")
        
        return all_candidate_urls
            
    else:
        print("⚠ Could not confirm that results loaded properly")
        print("This might be normal if no results match the filters")
        return []

    # keep browser open briefly for visual check
    time.sleep(3)
    driver.quit()

if __name__ == "__main__":
    main()
