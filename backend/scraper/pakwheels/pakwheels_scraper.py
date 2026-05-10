from playwright.sync_api import sync_playwright


class PakWheelsScraper:

    def search_cars(self, url):

        print("🌐 Opening PakWheels...")

        cars = []

        with sync_playwright() as p:

            browser = p.chromium.launch(headless=True)

            page = browser.new_page()

            page.goto(url, timeout=60000)

            page.wait_for_timeout(8000)

            # REAL LISTINGS
            listings = page.query_selector_all(
                ".search-title-row"
            )

            for item in listings:

                try:

                    title_element = item.query_selector("a")

                    title = (
                        title_element.inner_text().strip()
                        if title_element else "Unknown"
                    )

                    href = (
                        title_element.get_attribute("href")
                        if title_element else ""
                    )

                    full_url = (
                        f"https://www.pakwheels.com{href}"
                        if href else ""
                    )

                    # parent card
                    parent = item.evaluate_handle(
                        "node => node.parentElement.parentElement"
                    )

                    card_text = parent.inner_text()

                    cars.append({

                        "title": title,

                        "url": full_url,

                        "raw_text": card_text

                    })

                except Exception as e:

                    print("Card Error:", str(e))

                    continue

            browser.close()

        print(f"✅ Structured listings found: {len(cars)}")

        return cars