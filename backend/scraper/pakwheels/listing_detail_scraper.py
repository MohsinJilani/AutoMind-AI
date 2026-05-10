from playwright.sync_api import sync_playwright
import time


class ListingDetailScraper:

    def fetch_details(self, url):

        if not url:
            return {}

        try:

            with sync_playwright() as p:

                browser = p.chromium.launch(headless=True)
                page = browser.new_page()

                page.goto(url, timeout=60000)
                page.wait_for_timeout(4000)

                # --------------------------
                # DESCRIPTION
                # --------------------------
                try:
                    desc = page.query_selector(".description")
                    description = desc.inner_text().strip() if desc else ""
                except:
                    description = ""

                # --------------------------
                # SELLER NAME
                # --------------------------
                try:
                    seller = page.query_selector(".seller-name")
                    seller_name = seller.inner_text().strip() if seller else "Unknown"
                except:
                    seller_name = "Unknown"

                # --------------------------
                # PHONE NUMBER (IMPORTANT)
                # --------------------------
                phone = "Hidden"

                try:
                    # Try clicking show number button
                    btn = page.query_selector("button:has-text('Show Number')")
                    if btn:
                        btn.click()
                        page.wait_for_timeout(2000)

                    # Now extract phone
                    phone_el = page.query_selector(".phone-number")

                    if phone_el:
                        phone = phone_el.inner_text().strip()

                except Exception as e:
                    phone = "Hidden"

                browser.close()

                return {

                    "description": description,
                    "seller": seller_name,
                    "phone": phone,
                    "url": url

                }

        except Exception as e:

            return {
                "description": "",
                "seller": "Unknown",
                "phone": "Hidden",
                "url": url,
                "error": str(e)
            }