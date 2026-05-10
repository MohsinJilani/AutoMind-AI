class CarSchema:

    def normalize(self, car):

        return {
            "title": car.get("title", "Unknown"),
            "price": car.get("price", 0),
            "mileage": car.get("mileage", 0),
            "year": car.get("year", 2020),
            "city": car.get("city", "Unknown"),
            "url": car.get("url", "")
        }