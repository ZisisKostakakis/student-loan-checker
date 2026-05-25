"""
Student Loans Company (SLC) Balance Scraper Bot
This bot automates logging into the SLC portal and retrieving the student loan balance.
"""

import argparse
import os
import re
import time
from typing import Optional

from dotenv import load_dotenv
from playwright.sync_api import (
    Page,
    sync_playwright,
)


def parse_currency(text: str) -> Optional[float]:
    """Parse a GBP currency string from the SLC portal into a float.

    Handles strings like "£1,234.56", "1234.5", "-£10", " £ 0.00 ", "".
    Returns None on unparseable input — callers decide how to react.
    """
    if text is None:
        return None
    s = text.strip()
    if not s:
        return None
    # Strip currency symbols, commas, and surrounding whitespace.
    cleaned = re.sub(r"[£$€,\s]", "", s)
    try:
        return float(cleaned)
    except ValueError:
        return None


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

    def run(self) -> tuple[str, str, str, str, str]:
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
                (
                    balance,
                    salary_repayment,
                    direct_repayment,
                    interest_added,
                    interest_rate,
                ) = self._get_balance(page)

                if balance:
                    return (
                        balance,
                        salary_repayment,
                        direct_repayment,
                        interest_added,
                        interest_rate,
                    )
                else:
                    print("\n❌ Failed to retrieve balance")
                    return "", "", "", "", ""

            except Exception as e:
                print(f"\n❌ Error occurred: {str(e)}")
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
                except Exception:
                    continue

        except Exception as e:
            print(f"ℹ️ No cookie banner found or already accepted: {str(e)}")

    def _login(self, page: Page):
        """Enter email and password to log in."""
        try:
            # Wait for login form to be visible
            page.wait_for_load_state("domcontentloaded")

            # Enter email
            email_selector = 'input[type="text"][id="userId"]'
            email_field = page.locator(email_selector)
            email_field.fill(self.email)

            # Enter password
            password_selector = 'input[type="password"][id="password"]'
            password_field = page.locator(password_selector)
            password_field.fill(self.password)

            # Click submit button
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

            # Enter secret code
            code_selector = 'input[type="password"][id="secretAnswer"]'
            code_field = page.locator(code_selector)
            code_field.fill(self.secret_code)

            # Click verify button
            verify_selector = 'button[type="button"][id="action-primary-0"]'
            verify_button = page.locator(verify_selector)
            verify_button.click()

        except Exception as e:
            print(f"⚠️ Secret code entry issue: {str(e)}")
            raise

    def _get_balance(self, page: Page) -> tuple[str, str, str, str, str]:
        """
        Navigate to the balance page and scrape the remaining loan balance.

        Returns:
            Tuple of (balance, salary_repayment, direct_repayment, interest_added, interest_rate)
        """
        try:
            time.sleep(2)

            # Scrape balance
            balance_selector = '[id="balanceId_1"]'
            balance = page.locator(balance_selector).inner_text()

            # Scrape salary repayment
            salary_repayment_selector = '[id="salaryRepaymentAmountId-1"]'
            salary_repayment = page.locator(salary_repayment_selector).inner_text()

            # Scrape direct repayment
            direct_repayment_selector = '[id="directRepaymentAmountId-1"]'
            direct_repayment = page.locator(direct_repayment_selector).inner_text()

            # Scrape interest added
            interest_added_selector = '[id="interestAddedAmountId-1"]'
            interest_added = page.locator(interest_added_selector).inner_text()

            # Scrape interest rate
            interest_rate_selector = '[id="interestAsOfDateId-1"]'
            interest_rate = page.locator(interest_rate_selector).inner_text()

            return (
                balance,
                salary_repayment,
                direct_repayment,
                interest_added,
                interest_rate,
            )
        except Exception as e:
            print(f"❌ Failed to retrieve balance: {str(e)}")
            return "", "", "", "", ""


def _build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Student Loans Company balance scraper")
    group = p.add_mutually_exclusive_group()
    group.add_argument(
        "--headless",
        dest="headless",
        action="store_true",
        help="Run Chromium without a visible window (default)",
    )
    group.add_argument(
        "--headed",
        dest="headless",
        action="store_false",
        help="Run Chromium with a visible window (for debugging)",
    )
    # Default behaviour: headless unless SLC_HEADED=1 is set in the environment.
    p.set_defaults(headless=os.getenv("SLC_HEADED", "0") != "1")
    return p


def main():
    """Main entry point for the bot."""
    # Load environment variables from .env file
    load_dotenv()

    args = _build_arg_parser().parse_args()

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
        headless=args.headless,
    )

    (
        balance,
        salary_repayment,
        direct_repayment,
        interest_added,
        interest_rate,
    ) = bot.run()

    if not balance:
        print("❌ Error: Failed to retrieve balance")
        return

    print(f"\n{'=' * 50}")
    print(f"💰 Balance: {balance}")
    print(f"💼 Salary Repayment: {salary_repayment}")
    print(f"💳 Direct Repayment: {direct_repayment}")
    print(f"📈 Interest Added: {interest_added}")
    print(f"📊 Interest Rate: {interest_rate}")
    print(f"{'=' * 50}\n")


if __name__ == "__main__":
    main()
