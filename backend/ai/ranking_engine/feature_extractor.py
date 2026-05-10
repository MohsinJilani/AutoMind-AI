class FeatureExtractor:

    def extract_features(self, car):

        price = car.get("price", 0)
        mileage = car.get("mileage", 0)
        year = car.get("year", 2020)

        current_year = 2026

        age = current_year - year

        features = {

            "price_score": max(0, 100 - (price / 100000)),

            "mileage_score": max(0, 100 - (mileage / 5000)),

            "age_score": max(0, 100 - (age * 10))
        }

        return features