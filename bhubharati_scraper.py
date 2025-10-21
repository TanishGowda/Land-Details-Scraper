#!/usr/bin/env python3
"""
Bhu Bharati Document Details Web Scraper
Scrapes registered document details from the Telangana government portal
"""

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import logging
from datetime import datetime
import os

class BhubharatiScraper:
    def __init__(self):
        self.driver = None
        self.wait = None
        self.data_list = []
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('scraper.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_driver(self):
        """Setup Chrome WebDriver with appropriate options"""
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Uncomment the next line if you want to run headless
        # chrome_options.add_argument("--headless")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.wait = WebDriverWait(self.driver, 10)
            self.logger.info("Chrome WebDriver initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize WebDriver: {e}")
            raise
    
    def get_user_input(self):
        """Get user input for document number range and year"""
        print("\n" + "="*60)
        print("BHU BHARATI DOCUMENT DETAILS SCRAPER")
        print("="*60)
        
        try:
            start_doc = int(input("Enter starting document number: "))
            end_doc = int(input("Enter ending document number: "))
            year = int(input("Enter year (e.g., 2025): "))
            
            if start_doc > end_doc:
                raise ValueError("Starting document number cannot be greater than ending document number")
            
            if year < 2000 or year > 2030:
                raise ValueError("Please enter a valid year between 2000 and 2030")
            
            return start_doc, end_doc, year
        except ValueError as e:
            print(f"Invalid input: {e}")
            return self.get_user_input()
    
    def navigate_to_form(self):
        """Navigate to the Bhu Bharati document details form"""
        url = "https://bhubharati.telangana.gov.in/RegDocumentDetails"
        self.logger.info(f"Navigating to: {url}")
        self.driver.get(url)
        
        # Wait for the page to load
        self.wait.until(EC.presence_of_element_located((By.ID, "DocNo")))
        self.logger.info("Page loaded successfully")
    
    def debug_page_structure(self):
        """Debug method to inspect page structure"""
        try:
            all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
            self.logger.info(f"Total input elements found: {len(all_inputs)}")
            
            # Log first 10 inputs
            for idx, inp in enumerate(all_inputs[:10]):
                try:
                    inp_id = inp.get_attribute('id')
                    inp_name = inp.get_attribute('name')
                    inp_type = inp.get_attribute('type')
                    inp_class = inp.get_attribute('class')
                    inp_maxlength = inp.get_attribute('maxlength')
                    is_displayed = inp.is_displayed()
                    is_enabled = inp.is_enabled()
                    self.logger.info(f"Input {idx}: id={inp_id}, name={inp_name}, type={inp_type}, maxlength={inp_maxlength}, displayed={is_displayed}, enabled={is_enabled}")
                except:
                    pass
            
            # Specifically look for inputs with maxlength=6
            maxlength_6_inputs = self.driver.find_elements(By.XPATH, "//input[@maxlength='6']")
            self.logger.info(f"Inputs with maxlength=6: {len(maxlength_6_inputs)}")
            for idx, inp in enumerate(maxlength_6_inputs):
                try:
                    inp_id = inp.get_attribute('id')
                    inp_name = inp.get_attribute('name')
                    inp_type = inp.get_attribute('type')
                    is_displayed = inp.is_displayed()
                    is_enabled = inp.is_enabled()
                    self.logger.info(f"Maxlength6 Input {idx}: id={inp_id}, name={inp_name}, type={inp_type}, displayed={is_displayed}, enabled={is_enabled}")
                except:
                    pass
                    
        except Exception as e:
            self.logger.error(f"Debug failed: {e}")
    
    def fill_form(self, doc_number, year):
        """Fill the form with document number and year"""
        try:
            # Debug on first run - print to both log and console
            if doc_number == 1:
                self.debug_page_structure()
                print("Debug: Inspecting page structure (see scraper.log for details)")
            
            # Try multiple strategies to find the input fields
            input_fields = []
            
            # Strategy 1: Find by ID/name="DocNo" and nearby year input
            try:
                # Get the form row containing the document fields
                doc_row = self.driver.find_element(By.XPATH, "//input[@id='DocNo']/ancestor::div[@class='row'][1]")
                # Find all text inputs in this row with maxlength=6
                input_fields = doc_row.find_elements(By.XPATH, ".//input[@type='text' and @maxlength='6']")
                self.logger.info(f"Strategy 1: Found {len(input_fields)} input fields in document row")
                if len(input_fields) >= 2:
                    self.logger.info(f"Using Strategy 1 with {len(input_fields)} fields")
            except Exception as e:
                self.logger.warning(f"Strategy 1 failed: {e}")
            
            # Strategy 2: Find all visible inputs with maxlength=6 before district dropdown
            if len(input_fields) < 2:
                try:
                    # Find all inputs before the districtID dropdown
                    district_select = self.driver.find_element(By.ID, "districtID")
                    all_inputs = self.driver.find_elements(By.XPATH, "//input[@maxlength='6']")
                    # Filter to only visible, enabled ones that appear before the district dropdown
                    input_fields = []
                    for inp in all_inputs:
                        try:
                            # Check if element is displayed and enabled
                            if inp.is_displayed() and inp.is_enabled():
                                if inp.location['y'] < district_select.location['y']:
                                    input_fields.append(inp)
                                    self.logger.info(f"Found visible input: id={inp.get_attribute('id')}, name={inp.get_attribute('name')}")
                        except:
                            pass
                    self.logger.info(f"Strategy 2: Found {len(input_fields)} visible input fields before district dropdown")
                    if len(input_fields) >= 2:
                        self.logger.info(f"Using Strategy 2 with {len(input_fields)} fields")
                except Exception as e:
                    self.logger.warning(f"Strategy 2 failed: {e}")
            
            # Strategy 3: Just get all visible inputs with maxlength 6 and use first two
            if len(input_fields) < 2:
                try:
                    all_inputs = self.driver.find_elements(By.XPATH, "//input[@maxlength='6']")
                    # Filter for visible and enabled inputs only
                    input_fields = []
                    for inp in all_inputs:
                        try:
                            if inp.is_displayed() and inp.is_enabled():
                                input_fields.append(inp)
                        except:
                            pass
                    self.logger.info(f"Strategy 3: Found {len(input_fields)} visible input fields with maxlength=6")
                    if len(input_fields) >= 2:
                        self.logger.info(f"Using Strategy 3 with {len(input_fields)} fields")
                except Exception as e:
                    self.logger.warning(f"Strategy 3 failed: {e}")
            
            # Strategy 4: Look for year field by trying different selectors
            if len(input_fields) < 2:
                try:
                    # Try to find the document number field first
                    doc_field = self.driver.find_element(By.ID, "DocNo")
                    input_fields = [doc_field]
                    
                    # Try different approaches to find year field
                    year_field = None
                    
                    # Try finding by name or id patterns
                    year_selectors = [
                        "//input[@name='year']",
                        "//input[@id='year']", 
                        "//input[@name='Year']",
                        "//input[@id='Year']",
                        "//input[contains(@name, 'year')]",
                        "//input[contains(@id, 'year')]",
                        "//input[@maxlength='4']",  # Year might have maxlength 4
                        "//input[@maxlength='6'][2]",  # Second input with maxlength 6
                    ]
                    
                    for selector in year_selectors:
                        try:
                            year_field = self.driver.find_element(By.XPATH, selector)
                            if year_field.is_displayed() and year_field.is_enabled():
                                input_fields.append(year_field)
                                self.logger.info(f"Strategy 4: Found year field using selector: {selector}")
                                break
                        except:
                            continue
                    
                    if len(input_fields) >= 2:
                        self.logger.info(f"Using Strategy 4 with {len(input_fields)} fields")
                except Exception as e:
                    self.logger.warning(f"Strategy 4 failed: {e}")
            
            # Strategy 5: Handle case where year field appears after filling document number
            if len(input_fields) < 2:
                try:
                    # Get the document number field
                    doc_field = self.driver.find_element(By.ID, "DocNo")
                    input_fields = [doc_field]
                    
                    # Fill the document number first to trigger year field appearance
                    self.logger.info("Filling document number to trigger year field...")
                    doc_field.clear()
                    doc_field.send_keys(str(doc_number))
                    time.sleep(2)  # Wait for year field to appear
                    
                    # Now look for year field again
                    year_selectors = [
                        "//input[@maxlength='6' and @type='text' and position()>1]",
                        "//input[@maxlength='4' and @type='text']",
                        "//input[@type='text' and not(@id='DocNo')]"
                    ]
                    
                    for selector in year_selectors:
                        try:
                            year_fields = self.driver.find_elements(By.XPATH, selector)
                            for year_field in year_fields:
                                if year_field.is_displayed() and year_field.is_enabled():
                                    input_fields.append(year_field)
                                    self.logger.info(f"Strategy 5: Found year field using selector: {selector}")
                                    break
                            if len(input_fields) >= 2:
                                break
                        except:
                            continue
                    
                    if len(input_fields) >= 2:
                        self.logger.info(f"Using Strategy 5 with {len(input_fields)} fields")
                    else:
                        # If still no year field, we'll work with just document number
                        self.logger.warning("No year field found, will work with document number only")
                        input_fields = [doc_field]
                        
                except Exception as e:
                    self.logger.warning(f"Strategy 5 failed: {e}")
            
            if len(input_fields) < 1:
                raise Exception(f"Could not find document number field. Found {len(input_fields)} fields.")
            
            # Fill document number (first field)
            self.logger.info(f"Filling document number: {doc_number}")
            if not input_fields[0].get_attribute('value'):  # Only clear if not already filled
                input_fields[0].clear()
                time.sleep(0.3)
            input_fields[0].send_keys(str(doc_number))
            
            # Fill year (second field) if available
            if len(input_fields) >= 2:
                self.logger.info(f"Filling year: {year}")
                if not input_fields[1].get_attribute('value'):  # Only clear if not already filled
                    input_fields[1].clear()
                    time.sleep(0.3)
                input_fields[1].send_keys(str(year))
            else:
                self.logger.info(f"Year field not found, document number only: {doc_number}")
            
            # Select Vikarabad district (value="7")
            district_select = Select(self.driver.find_element(By.ID, "districtID"))
            district_select.select_by_value("7")
            
            # Wait for SRO dropdown to populate
            time.sleep(2)
            
            # Select Kotepally office
            sro_select = Select(self.driver.find_element(By.ID, "SRO"))
            # Try to find Kotepally option
            try:
                sro_select.select_by_visible_text("Kotepally")
            except:
                # If exact match fails, try partial match
                for option in sro_select.options:
                    if "kotepally" in option.text.lower():
                        sro_select.select_by_visible_text(option.text)
                        break
                else:
                    raise Exception("Kotepally office not found in dropdown")
            
            self.logger.info(f"Form filled for document {doc_number}/{year}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error filling form for document {doc_number}: {e}")
            return False
    
    def handle_captcha(self, doc_number):
        """Handle captcha input from user"""
        print(f"\n--- Document Number: {doc_number} ---")
        print("Please solve the captcha and click 'Fetch' button manually.")
        print("After clicking Fetch, press Enter in this terminal to continue...")
        
        # Wait for user to solve captcha and click fetch
        input("Press Enter after solving captcha and clicking Fetch button...")
        
        # Wait a moment for the page to process
        time.sleep(3)
    
    def extract_document_data(self, doc_number, year):
        """Extract document details from the results page"""
        try:
            # Wait for results to appear - try multiple selectors
            result_container = None
            selectors_to_try = [
                (By.ID, "land_detail"),
                (By.XPATH, "//div[contains(@class, 'land_detail')]"),
                (By.XPATH, "//div[contains(text(), 'Registered Document Details')]"),
                (By.XPATH, "//div[contains(text(), 'Document No.')]"),
                (By.XPATH, "//h3[contains(text(), 'Registered Document Details')]/.."),
            ]
            
            for selector_type, selector_value in selectors_to_try:
                try:
                    result_container = self.wait.until(EC.presence_of_element_located((selector_type, selector_value)))
                    self.logger.info(f"Found results container using selector: {selector_type} = {selector_value}")
                    break
                except:
                    continue
            
            if not result_container:
                self.logger.warning("No results container found")
                return None
            
            # Initialize data dictionary
            data = {
                'Document_Number': f"{doc_number}/{year}",
                'Tahsildar_Joint_Registrar_Office': '',
                'Seller': '',
                'Buyer': '',
                'Survey_No_Sub_Division_No': '',
                'Extent_Transacted_Ac_Gts': '',
                'Date_of_Registration': '',
                'Scraped_At': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # Extract data by looking for specific patterns in the HTML structure
            try:
                # Get all div elements with col classes
                col_divs = result_container.find_elements(By.XPATH, ".//div[contains(@class, 'col-')]")
                self.logger.info(f"Found {len(col_divs)} column divs")
                
                # Debug: Log all column divs
                for idx, div in enumerate(col_divs):
                    self.logger.info(f"Column {idx}: '{div.text.strip()}'")
                
                # Create a mapping of labels to their values - process each column individually
                for idx, div in enumerate(col_divs):
                    text = div.text.strip()
                    
                    # Skip the header
                    if 'Registered Document Details' in text:
                        continue
                    
                    # Map based on content patterns
                    if text == 'Document No.' and idx + 1 < len(col_divs):
                        data['Document_Number'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Document_Number: {data['Document_Number']}")
                    elif text == 'Tahsildar & Joint Registrar Office' and idx + 1 < len(col_divs):
                        data['Tahsildar_Joint_Registrar_Office'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Tahsildar_Joint_Registrar_Office: {data['Tahsildar_Joint_Registrar_Office']}")
                    elif text == 'Seller' and idx + 1 < len(col_divs):
                        data['Seller'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Seller: {data['Seller']}")
                    elif text == 'Buyer' and idx + 1 < len(col_divs):
                        data['Buyer'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Buyer: {data['Buyer']}")
                    elif text == 'Principal' and idx + 1 < len(col_divs):
                        data['Seller'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Seller (Principal): {data['Seller']}")
                    elif text == 'Attorney' and idx + 1 < len(col_divs):
                        data['Buyer'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Buyer (Attorney): {data['Buyer']}")
                    elif text == 'Survey No./ Sub-Division No.' and idx + 1 < len(col_divs):
                        data['Survey_No_Sub_Division_No'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Survey_No_Sub_Division_No: {data['Survey_No_Sub_Division_No']}")
                    elif text == 'Extent Transacted (Ac.Gts)' and idx + 1 < len(col_divs):
                        data['Extent_Transacted_Ac_Gts'] = col_divs[idx + 1].text.strip()
                        self.logger.info(f"Set Extent_Transacted_Ac_Gts: {data['Extent_Transacted_Ac_Gts']}")
                
                # Look for registration date in disclaimer div
                try:
                    disclaimer_div = result_container.find_element(By.ID, "disclaimerDiv")
                    disclaimer_text = disclaimer_div.text.strip()
                    
                    # Extract date from text like "registered at ... on 02-Jan-2025"
                    if 'on ' in disclaimer_text:
                        date_part = disclaimer_text.split('on ')[-1].strip()
                        data['Date_of_Registration'] = date_part
                except:
                    pass
                
                # Alternative approach: look for strong tags and their siblings
                strong_tags = result_container.find_elements(By.TAG_NAME, "strong")
                self.logger.info(f"Found {len(strong_tags)} strong tags")
                
                for strong in strong_tags:
                    strong_text = strong.text.strip()
                    try:
                        # Find the next sibling element
                        next_element = strong.find_element(By.XPATH, "following-sibling::*")
                        next_text = next_element.text.strip()
                        
                        self.logger.info(f"Strong: '{strong_text}' -> Next: '{next_text}'")
                        
                        # Map based on strong tag content
                        if 'Document No.' in strong_text:
                            data['Document_Number'] = next_text
                        elif 'Tahsildar' in strong_text and 'Office' in strong_text:
                            data['Tahsildar_Joint_Registrar_Office'] = next_text
                        elif 'Seller' in strong_text:
                            data['Seller'] = next_text
                        elif 'Buyer' in strong_text:
                            data['Buyer'] = next_text
                        elif 'Survey No.' in strong_text or 'Sub-Division No.' in strong_text:
                            data['Survey_No_Sub_Division_No'] = next_text
                        elif 'Extent Transacted' in strong_text:
                            data['Extent_Transacted_Ac_Gts'] = next_text
                    except:
                        pass
                
                self.logger.info(f"Final extracted data: {data}")
                
            except Exception as e:
                self.logger.warning(f"Could not extract all data for document {doc_number}: {e}")
            
            # Check if any meaningful data was extracted
            if any(data[key] for key in ['Seller', 'Buyer', 'Tahsildar_Joint_Registrar_Office']):
                self.logger.info(f"Successfully extracted data for document {doc_number}")
                return data
            else:
                self.logger.warning(f"No data found for document {doc_number}")
                return None
                
        except TimeoutException:
            self.logger.warning(f"Timeout waiting for results for document {doc_number}")
            return None
        except Exception as e:
            self.logger.error(f"Error extracting data for document {doc_number}: {e}")
            return None
    
    def reset_form(self):
        """Reset the form for next iteration"""
        try:
            reset_button = self.driver.find_element(By.XPATH, "//input[@value='Reset']")
            reset_button.click()
            time.sleep(1)
            self.logger.info("Form reset successfully")
        except Exception as e:
            self.logger.warning(f"Could not reset form: {e}")
    
    def save_to_excel(self, filename=None):
        """Save extracted data to Excel file"""
        if not filename:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'bhubharati_documents_{timestamp}.xlsx'
        
        if self.data_list:
            df = pd.DataFrame(self.data_list)
            df.to_excel(filename, index=False)
            self.logger.info(f"Data saved to {filename}")
            print(f"\nData saved to: {filename}")
            print(f"Total records: {len(self.data_list)}")
        else:
            self.logger.warning("No data to save")
    
    def run_scraper(self):
        """Main method to run the scraper"""
        try:
            # Get user input
            start_doc, end_doc, year = self.get_user_input()
            
            # Setup driver and navigate to form
            self.setup_driver()
            self.navigate_to_form()
            
            print(f"\nStarting scraper for documents {start_doc} to {end_doc} for year {year}")
            print("District: Vikarabad, Tahsildar Office: Kotepally")
            
            # Iterate through document numbers
            for doc_number in range(start_doc, end_doc + 1):
                try:
                    print(f"\nProcessing document {doc_number} ({doc_number - start_doc + 1}/{end_doc - start_doc + 1})")
                    
                    # Fill form
                    if not self.fill_form(doc_number, year):
                        self.logger.error(f"Failed to fill form for document {doc_number}")
                        continue
                    
                    # Handle captcha
                    self.handle_captcha(doc_number)
                    
                    # Extract data
                    data = self.extract_document_data(doc_number, year)
                    if data:
                        self.data_list.append(data)
                        print(f"✓ Data extracted for document {doc_number}")
                    else:
                        print(f"✗ No data found for document {doc_number}")
                    
                    # Reset form for next iteration
                    if doc_number < end_doc:
                        self.reset_form()
                        time.sleep(2)
                    
                except Exception as e:
                    self.logger.error(f"Error processing document {doc_number}: {e}")
                    continue
            
            # Save data to Excel
            self.save_to_excel()
            
        except Exception as e:
            self.logger.error(f"Fatal error in scraper: {e}")
        finally:
            if self.driver:
                self.driver.quit()
                self.logger.info("Browser closed")

def main():
    """Main function"""
    scraper = BhubharatiScraper()
    scraper.run_scraper()

if __name__ == "__main__":
    main()
