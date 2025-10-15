# Student Loans Company (SLC) Balance Scraper Bot

An automated bot using Playwright to log into the Student Loans Company portal and retrieve your student loan balance.

## Features

- 🔐 Automated login with email and password
- 🔑 Two-factor authentication (2FA) / secret code support
- 💰 Comprehensive data scraping:
  - Current loan balance
  - Salary repayments
  - Direct repayments
  - Interest added
  - Current interest rate
- 🎯 Robust error handling

## Prerequisites

- Python 3.11 or higher
- Valid SLC account credentials
- Git (for cloning the repository)

## Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd student-loan-checker
   ```
   
   Replace `<repository-url>` with your actual repository URL.

2. **Install Python dependencies**:

   Using `pip`:
   ```bash
   pip install -r requirements.txt
   ```

   Or using `uv` (recommended):
   ```bash
   uv pip install -r requirements.txt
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

### Programmatic Usage

You can also import and use the `SLCBot` class in your own Python scripts:

```python
from slc_bot import SLCBot

bot = SLCBot(
    email="your.email@example.com",
    password="your_password",
    secret_code="your_secret_code",
    headless=False
)

balance, salary_repayment, direct_repayment, interest_added, interest_rate = bot.run()
print(f"Balance: {balance}")
```

### Headless Mode

To run the bot in headless mode (no visible browser), modify the `main()` function in `slc_bot.py`:

```python
bot = SLCBot(
    email=email,
    password=password,
    secret_code=secret_code or "",
    headless=True  # Set to True for headless mode
)
```

## Output

The bot will:
- Display progress messages in the terminal
- Display all loan information in a formatted output

Example output:
```
🚀 Starting SLC Balance Scraper Bot...
📍 Navigating to: https://logon.slc.co.uk/welcome/secured/login?svc=ors&_locale=en_GB_GOVUK
🔐 Logging in with credentials...
🔑 Entering secret code...
💰 Retrieving loan balance...

✅ Successfully retrieved balance: £12,345.67

==================================================
💰 Balance: £12,345.67
💼 Salary Repayment: -£123.45
💳 Direct Repayment: -£500.00
📈 Interest Added: +£234.56
📊 Interest Rate: 5.5%
==================================================
```

## Project Structure

```
student-loan-checker/
├── slc_bot.py          # Main bot implementation
├── requirements.txt    # Python dependencies
├── pyproject.toml      # Project metadata
├── env_example.txt     # Example environment variables file
├── .gitignore         # Git ignore rules
└── README.md          # This file
```

## Data Extracted

The bot extracts the following information:
- **Balance**: Your current outstanding student loan balance
- **Salary Repayment**: Repayments made through salary deductions
- **Direct Repayment**: Direct payments made to SLC
- **Interest Added**: Interest accrued on your loan
- **Interest Rate**: Current interest rate applied to your loan

## Troubleshooting

### Cookies Blocked Error

If you see "Cookies blocked" on the login page, the bot will attempt to handle cookie consent automatically. If this fails, check that your browser settings allow cookies.

### Two-Factor Authentication

If your account uses 2FA, make sure to provide the `SLC_SECRET_CODE` in your `.env` file. Note: This is the **secret code** you use to log in, not a time-based OTP code.

### Login Issues

If login fails:
1. Verify your credentials in the `.env` file
2. Try logging in manually to ensure your account is accessible
3. Check the error message in the console

### Balance Not Found

If the bot cannot find the balance:
1. The SLC website structure may have changed - update the selectors in `slc_bot.py`
2. Check if you're successfully logged in by running with `headless=False`
3. Review the error messages in the console

## Security Notes

⚠️ **Important Security Information**:

- Never commit your `.env` file to version control
- Keep your credentials secure
- This bot stores credentials in environment variables only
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

## Requirements

- Python 3.11+
- playwright>=1.55.0
- python-dotenv>=1.1.1

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is provided as-is for educational purposes. Use responsibly and in accordance with the Student Loans Company's terms of service.

## Disclaimer

This bot is for personal use only. Automated access to websites may violate terms of service. Use at your own risk. The author is not responsible for any misuse or consequences of using this bot.

## Support

If you encounter any issues or have questions, please open an issue on the GitHub repository.

