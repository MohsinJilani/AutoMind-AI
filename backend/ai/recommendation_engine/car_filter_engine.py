class CarFilterEngine:

    def filter(self, cars, intent):

        filtered = []

        car_type = intent.get("type", "family")

        # -------------------------
        # FAMILY CARS
        # -------------------------

        family_keywords = [

            "civic",
            "corolla",
            "city",
            "accord",
            "br-v",
            "vezel",
            "alto",
            "wagonr"

        ]

        # -------------------------
        # FAMILY REJECTION
        # -------------------------

        family_reject = [

            "cr-z",
            "supra",
            "mustang",
            "sports",
            "coupe"

        ]

        # -------------------------
        # SPORT CARS
        # -------------------------

        sport_keywords = [

            "cr-z",
            "supra",
            "mustang",
            "type r",
            "gt"

        ]

        for car in cars:

            title = car.get("title", "").lower()

            # -------------------------
            # FAMILY
            # -------------------------

            if car_type == "family":

                # reject sports cars
                if any(
                    bad in title
                    for bad in family_reject
                ):
                    continue

                if any(
                    good in title
                    for good in family_keywords
                ):

                    filtered.append(car)

            # -------------------------
            # SPORT
            # -------------------------

            elif car_type == "sport":

                if any(
                    sport in title
                    for sport in sport_keywords
                ):

                    filtered.append(car)

        return filtered