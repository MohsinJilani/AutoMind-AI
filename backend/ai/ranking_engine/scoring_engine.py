class ScoringEngine:

    def calculate_score(self, features):

        score = (

            features["price_score"] * 0.4 +

            features["mileage_score"] * 0.3 +

            features["age_score"] * 0.3
        )

        return round(score, 2)