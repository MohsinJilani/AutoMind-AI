from scraper.pakwheels.pakwheels_scraper import PakWheelsScraper
from scraper.pakwheels.pakwheels_parser import PakWheelsParser
from scraper.pakwheels.pakwheels_cleaner import PakWheelsCleaner


class PakWheelsService:

    def __init__(self):
        self.scraper = PakWheelsScraper()
        self.parser = PakWheelsParser()
        self.cleaner = PakWheelsCleaner()

    def get_cars(self, url):

        try:
            print("🔍 Scraping PakWheels...")

            # 1. SCRAPE
            html = self.scraper.search_cars(url)

            if not html:
                print("⚠️ Empty HTML received")
                return []

            # 2. PARSE
            parsed = self.parser.parse(html)

            if not parsed:
                print("⚠️ Parser returned empty data")
                return []

            # 3. CLEAN
            cleaned = self.cleaner.clean(parsed)

            if not cleaned:
                print("⚠️ Cleaner returned empty data")
                return []

            print(f"✅ Cars found: {len(cleaned)}")

            return cleaned

        except Exception as e:

            print("❌ Scraper Error:", str(e))

            return []