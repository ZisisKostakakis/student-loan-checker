"""
Student Loans Company (SLC) Balance Scraper Bot
This bot automates logging into the SLC portal and retrieving the student loan balance.
"""

import os
import time

from dotenv import load_dotenv
from playwright.sync_api import (
    Browser,
    Page,
    sync_playwright,
)
from playwright.sync_api import (
    TimeoutError as PlaywrightTimeoutError,
)


class SLCBot:
    """Bot to automate Student Loans Company login and balance retrieval."""

    def __init__(
        self, email: str, password: str, secret_code: str, headless: bool = False
    ):
        """
        Initialize the SLC bot with credentials.

        Args:
            email: SLC account email
            password: SLC account password
            secret_code: Two-factor authentication code
            headless: Whether to run browser in headless mode
        """
        self.email = email
        self.password = password
        self.secret_code = secret_code
        self.headless = headless
        self.login_url = (
            "https://logon.slc.co.uk/welcome/secured/login?svc=ors&_locale=en_GB_GOVUK"
        )

    def run(self) -> tuple[str, str, str, str, str, str]:
        """Main execution method."""
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=self.headless)
            context = browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            )
            page = context.new_page()

            try:
                print("🚀 Starting SLC Balance Scraper Bot...")

                # Step 1: Navigate to login page
                print(f"📍 Navigating to: {self.login_url}")
                page.goto(self.login_url, wait_until="networkidle", timeout=60000)

                # Handle cookie consent if present
                self._handle_cookies(page)

                # Step 2: Login with email and password
                print("🔐 Logging in with credentials...")
                self._login(page)

                # Step 3: Handle two-factor authentication / secret code
                print("🔑 Entering secret code...")
                self._enter_secret_code(page)

                # Step 4: Navigate to balance page and scrape
                print("💰 Retrieving loan balance...")
                balance, salary_repayment, direct_repayment, interest_added, interest_as_of_date, interest_as_of_date = self._get_balance(page)

                if balance:
                    print(f"\n✅ Successfully retrieved balance: {balance}")
                    return balance, salary_repayment, direct_repayment, interest_added, interest_as_of_date, interest_as_of_date
                else:
                    print("\n❌ Failed to retrieve balance")
                    return "", "", "", "", "", ""

            except Exception as e:
                print(f"\n❌ Error occurred: {str(e)}")
                # Take screenshot for debugging
                # screenshot_path = f"screenshots/error_{int(time.time())}.png"
                # os.makedirs("screenshots", exist_ok=True)
                # page.screenshot(path=screenshot_path)
                # print(f"📸 Screenshot saved to: {screenshot_path}")
                raise

            finally:
                # Keep browser open for a moment to see results
                time.sleep(2)
                context.close()
                browser.close()
                print("🔒 Browser closed")

    def _handle_cookies(self, page: Page):
        """Accept cookies if the consent banner appears."""
        try:
            # Look for accept cookies button
            accept_button_selectors = [
                'button:has-text("Accept")',
                'button:has-text("Accept cookies")',
                'button:has-text("Accept all cookies")',
                "#accept-cookies",
                ".accept-cookies",
            ]

            for selector in accept_button_selectors:
                try:
                    if page.locator(selector).is_visible(timeout=3000):
                        page.locator(selector).click()
                        print("✅ Accepted cookies")
                        page.wait_for_timeout(1000)
                        return
                except Exception as e:
                    continue

        except Exception as e:
            print(f"ℹ️ No cookie banner found or already accepted: {str(e)}")

    def _login(self, page: Page):
        """Enter email and password to log in."""
        try:
            # Wait for login form to be visible
            page.wait_for_load_state("domcontentloaded")

            # Look for email/username field
            email_selector = 'input[type="text"][id="userId"]'
            email_field = page.locator(email_selector)
            email_field.fill(self.email)

            password_selector = 'input[type="password"][id="password"]'

            password_field = page.locator(password_selector)
            password_field.fill(self.password)

            submit_selector = 'button[type="button"][id="action-primary-0"]'

            submit_button = page.locator(submit_selector)

            submit_button.click()

            page.wait_for_load_state("networkidle", timeout=30000)

        except Exception as e:
            print(f"❌ Login failed: {str(e)}")
            raise

    def _enter_secret_code(self, page: Page):
        """Enter the two-factor authentication secret code."""
        try:
            # Wait for 2FA page to load
            page.wait_for_load_state("domcontentloaded")
            time.sleep(2)  # Give page time to fully render

            # Look for secret code / 2FA input field
            code_selector = 'input[type="password"][id="secretAnswer"]'

            code_field = page.locator(code_selector)
            code_field.fill(self.secret_code)

            if not code_field:
                # Maybe we're already past 2FA or it's not required
                print(
                    "ℹ️ No secret code field found - might not be required or already passed"
                )
                return

            # Enter the secret code
            code_field.fill(self.secret_code)

            verify_selector = 'button[type="button"][id="action-primary-0"]'

            verify_button = page.locator(verify_selector)

            verify_button.click()

        except Exception as e:
            print(f"⚠️ Secret code entry issue: {str(e)}")
            raise

    def _get_balance(self, page: Page) -> tuple[str, str, str, str, str, str]:
        """
        Navigate to the balance page and scrape the remaining loan balance.

        Returns:
            The loan balance as a string, or None if not found
        """
        try:
            time.sleep(2)

            # Look for balance on current page first
            """
            <p class="govuk-body govuk-!-margin-bottom-3 govuk-!-font-size-36" id="balanceId_1">
                    £22,299.56
            &nbsp;&nbsp;&nbsp;&nbsp;<label id="plantype-name-undergraduatePlan2" style="display: none"> Plan 2 </label> 
                </p>
            """
            balance_selector = '[id="balanceId_1"]'
            balance_field = page.locator(balance_selector)
            balance = balance_field.inner_text()
            """
            <td id="salaryRepaymentAmountId-1" class="govuk-table__cell govuk-phase-banner__text" style="text-align: right;font-size: 18px;white-space: nowrap;">
                    -£764.00
            </td>
            """
            salary_repayment_selector = '[id="salaryRepaymentAmountId-1"]'
            salary_repayment_field = page.locator(salary_repayment_selector)
            salary_repayment = salary_repayment_field.inner_text()

            """
            <td id="directRepaymentAmountId-1" class="govuk-table__cell govuk-phase-banner__text" style="text-align: right;font-size: 18px;white-space: nowrap;">
                    -£1,500.00
             </td>
            """
            direct_repayment_selector = '[id="directRepaymentAmountId-1"]'
            direct_repayment_field = page.locator(direct_repayment_selector)
            direct_repayment = direct_repayment_field.inner_text()

            """
            <td id="interestAddedAmountId-1" class="govuk-table__cell" style="text-align: right;font-size: 18px;white-space: nowrap;">
                        +£481.14
            </td>
            """
            interest_added_selector = '[id="interestAddedAmountId-1"]'
            interest_added_field = page.locator(interest_added_selector)
            interest_added = interest_added_field.inner_text()

            """
            <p id="interestAsOfDateId-1" class="govuk-body" style="font-size: 24px;margin-top: -5px; margin-bottom: 20px; ">
                                <!-- when paymentInterestRate and repaymentInterestRate are not null -->
                                    3.2%
                                    <!-- when repaymentInterestRate is null or '0' and paymentInterestRate is not null then show paymentInterestRate-->
                            </p>
            """
            interest_as_of_date_selector = '[id="interestAsOfDateId-1"]'
            interest_as_of_date_field = page.locator(interest_as_of_date_selector)
            interest_as_of_date = interest_as_of_date_field.inner_text()

            return (
                balance,
                salary_repayment,
                direct_repayment,
                interest_added,
                interest_as_of_date,
                interest_as_of_date,
            )
        except Exception as e:
            print(f"❌ Failed to retrieve balance: {str(e)}")
            return "", "", "", "", "", ""


def main():
    """Main entry point for the bot."""
    # Load environment variables from .env file
    load_dotenv()

    # Get credentials from environment variables
    email = os.getenv("SLC_EMAIL")
    password = os.getenv("SLC_PASSWORD")
    secret_code = os.getenv("SLC_SECRET_CODE")

    # Validate credentials
    if not email or not password:
        print("❌ Error: Missing credentials!")
        print("Please create a .env file with your SLC_EMAIL and SLC_PASSWORD")
        print("See env_example.txt for the template")
        return

    if not secret_code:
        print("⚠️ Warning: No SLC_SECRET_CODE provided")
        print("If 2FA is enabled, the bot may fail at the verification step")

    # Create and run the bot
    bot = SLCBot(
        email=email,
        password=password,
        secret_code=secret_code or "",
        headless=False,  # Set to True to run without visible browser
    )

    balance, salary_repayment, direct_repayment, interest_added, interest_as_of_date, interest_as_of_date = bot.run()
    if not balance:
        print("❌ Error: Failed to retrieve balance")
        return

    if balance:
        print(f"\n{'=' * 50}")
        print(f"🎯 FINAL RESULT: Your student loan balance is {balance}")
        print(f"🎯 FINAL RESULT: Your student loan salary repayment is {salary_repayment}")
        print(f"🎯 FINAL RESULT: Your student loan direct repayment is {direct_repayment}")
        print(f"🎯 FINAL RESULT: Your student loan interest added is {interest_added}")
        print(f"🎯 FINAL RESULT: Your student loan interest as of date is {interest_as_of_date}")
        print(f"{'=' * 50}\n")


if __name__ == "__main__":
    main()
