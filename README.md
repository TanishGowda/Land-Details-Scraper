# Bhu Bharati Document Details Web Scraper

A Python web scraper for extracting registered document details from the Telangana government's Bhu Bharati portal.

## Features

- Automated form filling for document number and year
- Automatic selection of Vikarabad district and Kotepally Tahsildar office
- Interactive captcha handling
- Data extraction for document details
- Excel output with all extracted information
- Comprehensive logging and error handling

## Prerequisites

1. **Python 3.7 or higher**
2. **Google Chrome browser** (latest version recommended)
3. **ChromeDriver** (will be automatically managed by webdriver-manager)

## Installation

1. **Clone or download** this repository to your local machine

2. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the scraper:**
   ```bash
   python bhubharati_scraper.py
   ```

2. **Follow the prompts:**
   - Enter the starting document number
   - Enter the ending document number  
   - Enter the year (e.g., 2025)

3. **For each document:**
   - The scraper will automatically fill the form
   - You'll be prompted to solve the captcha manually
   - Click the "Fetch" button in the browser
   - Press Enter in the terminal to continue

4. **Results:**
   - Data is automatically extracted and saved to an Excel file
   - The Excel file will be created in the same directory as the script
   - File naming format: `bhubharati_documents_YYYYMMDD_HHMMSS.xlsx`

## Output Data

The Excel file will contain the following columns:

- **Document_Number**: Document number and year (e.g., "1/2025")
- **Tahsildar_Joint_Registrar_Office**: Office name
- **Seller**: Seller name
- **Buyer**: Buyer name  
- **Survey_No_Sub_Division_No**: Survey number/sub-division
- **Extent_Transacted_Ac_Gts**: Extent of land transacted
- **Date_of_Registration**: Registration date
- **Scraped_At**: Timestamp when data was scraped

## Configuration

The scraper is configured to work with:
- **District**: Vikarabad (వికారాబాద్)
- **Tahsildar Office**: Kotepally

To modify these settings, edit the `fill_form` method in the script.

## Important Notes

1. **Captcha Handling**: The scraper requires manual captcha solving due to the complexity of the captcha system
2. **Rate Limiting**: The scraper includes delays between requests to avoid overwhelming the server
3. **Error Handling**: The scraper continues processing even if individual documents fail
4. **Logging**: All activities are logged to `scraper.log` file

## Troubleshooting

### Common Issues:

1. **ChromeDriver Issues:**
   - Ensure Google Chrome is installed and updated
   - The script uses webdriver-manager to automatically handle ChromeDriver

2. **Element Not Found:**
   - Check if the website structure has changed
   - Verify internet connection

3. **Captcha Issues:**
   - Make sure to solve the captcha correctly
   - If captcha fails, the scraper will continue with the next document

4. **Excel File Not Created:**
   - Ensure you have write permissions in the script directory
   - Check if openpyxl is properly installed

## Legal Disclaimer

This scraper is for educational and research purposes only. Please ensure you comply with the website's terms of service and applicable laws when using this tool. The user is responsible for any legal implications of automated data collection.

## Support

For issues or questions:
1. Check the `scraper.log` file for detailed error messages
2. Ensure all dependencies are properly installed
3. Verify that the target website is accessible

## License

This project is provided as-is for educational purposes. Use responsibly and in accordance with applicable laws and regulations.
