import re


class IntentEngine:

    def extract(self, query):

        query = query.lower()

        intent = {
            "budget": None,
            "brand": None,
            "type": "family"
        }

        # -------------------------
        # BUDGET EXTRACTION
        # -------------------------

        lakh_match = re.search(
            r'(\d+)\s*lakh',
            query
        )

        if lakh_match:

            intent["budget"] = (
                int(lakh_match.group(1)) * 100000
            )

        else:

            number_match = re.search(r'\d+', query)

            if number_match:

                intent["budget"] = int(
                    number_match.group()
                )

        # -------------------------
        # BRAND DETECTION
        # -------------------------

        brands = [
            "toyota",
            "honda",
            "suzuki",
            "kia",
            "hyundai"
        ]

        for brand in brands:

            if brand in query:

                intent["brand"] = brand.title()

        # -------------------------
        # TYPE DETECTION
        # -------------------------

        if "family" in query:
            intent["type"] = "family"

        elif "sport" in query:
            intent["type"] = "sport"

        elif "suv" in query:
            intent["type"] = "suv"

        return intent