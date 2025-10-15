# Student Loans Company (SLC) Balance Scraper Bot

An automated bot using Playwright to log into the Student Loans Company portal and retrieve your student loan balance.

## Features

- 🔐 Automated login with email and password
- 🔑 Two-factor authentication (2FA) / secret code support
- 💰 Automatic balance scraping
- 📸 Screenshot capture for debugging
- 🎯 Robust error handling

## Prerequisites

- Python 3.8 or higher
- Valid SLC account credentials

## Installation

1. **Clone the repository** (if not already cloned):
   ```bash
   cd /Users/zisiskostakakis/Documents/GitHub/playright-auto
   ```

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**:
   ```bash
   playwright install chromium
   ```

## Configuration

1. **Create a `.env` file** in the project root:
   ```bash
   cp env_example.txt .env
   ```

2. **Edit the `.env` file** with your credentials:
   ```env
   SLC_EMAIL=your.email@example.com
   SLC_PASSWORD=your_password_here
   SLC_SECRET_CODE=your_secret_code_here
   ```

   **Note**: Keep your `.env` file secure and never commit it to version control!

## Usage

### Basic Usage

Run the bot with:
```bash
python slc_bot.py
```

The bot will:
1. Navigate to the SLC login page
2. Enter your email and password
3. Handle the secret code/2FA if required
4. Navigate to the balance page
5. Scrape and display your student loan balance

### Headless Mode

To run the bot in headless mode (no visible browser), edit `slc_bot.py` and change:
```python
bot = SLCBot(
    email=email,
    password=password,
    secret_code=secret_code or "",
    headless=True  # Change to True
)
```

## Output

The bot will:
- Display progress messages in the terminal
- Save screenshots to the `screenshots/` folder for debugging
- Display the final balance in a formatted output

Example output:
```
🚀 Starting SLC Balance Scraper Bot...
📍 Navigating to: https://logon.slc.co.uk/welcome/secured/login?svc=ors&_locale=en_GB_GOVUK
🔐 Logging in with credentials...
✓ Entered email: your.email@example.com
✓ Entered password
✓ Clicked submit button
🔑 Entering secret code...
✓ Entered secret code
💰 Retrieving loan balance...
💰 Found potential balance amounts: ['£12,345.67']

==================================================
🎯 FINAL RESULT: Your student loan balance is £12,345.67
==================================================
```

## Screenshots

The bot automatically saves screenshots during execution:
- `screenshots/dashboard_*.png` - Dashboard/home page
- `screenshots/balance_page_*.png` - Balance page
- `screenshots/error_*.png` - Error screenshots for debugging
- `screenshots/page_content_*.html` - HTML content for debugging

## Troubleshooting

### Cookies Blocked Error

If you see "Cookies blocked" on the login page, the bot will attempt to handle cookie consent automatically. If this fails, check that your browser settings allow cookies.

### Two-Factor Authentication

If your account uses 2FA, make sure to provide the `SLC_SECRET_CODE` in your `.env` file. Note: This is the **secret code** you use to log in, not a time-based OTP code.

### Balance Not Found

If the bot cannot find the balance:
1. Check the screenshots in the `screenshots/` folder
2. Review the HTML content saved in `screenshots/page_content_*.html`
3. The SLC website structure may have changed - update the selectors in `slc_bot.py`

### Login Issues

If login fails:
1. Verify your credentials in the `.env` file
2. Try logging in manually to ensure your account is accessible
3. Check the error screenshots in the `screenshots/` folder

## Security Notes

⚠️ **Important Security Information**:

- Never commit your `.env` file to version control
- Keep your credentials secure
- This bot stores credentials in environment variables only
- Screenshots may contain sensitive information - handle with care
- Consider using a password manager or secure vault for credentials

## Customization

### Adjusting Wait Times

If the bot is running too fast or too slow for your internet connection, adjust the timeout values in `slc_bot.py`:

```python
page.goto(self.login_url, wait_until='networkidle', timeout=60000)  # 60 seconds
```

### Changing Selectors

If the SLC website changes its structure, you may need to update the CSS selectors in:
- `_login()` method - for email/password fields
- `_enter_secret_code()` method - for 2FA fields
- `_get_balance()` method - for balance elements

## License

This project is provided as-is for educational purposes. Use responsibly and in accordance with the Student Loans Company's terms of service.

## Disclaimer

This bot is for personal use only. Automated access to websites may violate terms of service. Use at your own risk. The author is not responsible for any misuse or consequences of using this bot.

