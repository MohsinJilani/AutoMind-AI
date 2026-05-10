class FallbackRecommender:

    def recommend(self, intent):

        car_type = intent.get("type")
        budget = intent.get("budget", 3000000)

        recommendations = []

        # -------------------------
        # FAMILY CARS
        # -------------------------

        if car_type == "family":

            recommendations = [

                {
                    "title": "Toyota Corolla Altis",
                    "price": 2900000,
                    "reason": "Excellent resale and family comfort"
                },

                {
                    "title": "Honda City",
                    "price": 2700000,
                    "reason": "Reliable sedan with low maintenance"
                },

                {
                    "title": "Suzuki Ciaz",
                    "price": 2500000,
                    "reason": "Spacious interior and fuel efficient"
                }

            ]

        # -------------------------
        # SPORT CARS
        # -------------------------

        elif car_type == "sport":

            recommendations = [

                {
                    "title": "Honda Civic RS",
                    "price": 3000000,
                    "reason": "Sporty look with strong performance"
                },

                {
                    "title": "Toyota GT86",
                    "price": 2900000,
                    "reason": "Excellent driving experience"
                }

            ]

        return recommendations