from scraper.pakwheels.pakwheels_scraper import PakWheelsScraper
from scraper.pakwheels.pakwheels_parser import PakWheelsParser
from scraper.pakwheels.pakwheels_cleaner import PakWheelsCleaner

URL = "https://www.pakwheels.com/used-cars/"

scraper = PakWheelsScraper()

html = scraper.search_cars(URL)

parser = PakWheelsParser()

cars = parser.parse(html)

cleaner = PakWheelsCleaner()

cleaned_cars = cleaner.clean(cars)

print(cleaned_cars)

scraper.close()