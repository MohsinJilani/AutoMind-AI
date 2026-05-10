from scraper.pakwheels.pakwheels_service import PakWheelsService

service = PakWheelsService()

url = "https://www.pakwheels.com/used-cars/search/-/"

cars = service.get_cars(url)

print(cars)