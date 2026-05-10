from scraper.schemas.car_schema import CarSchema

class PakWheelsCleaner:

    def __init__(self):
        self.schema = CarSchema()

    def clean(self, cars):

        cleaned = []

        for car in cars:

            normalized = self.schema.normalize(car)

            cleaned.append(normalized)

        return cleaned