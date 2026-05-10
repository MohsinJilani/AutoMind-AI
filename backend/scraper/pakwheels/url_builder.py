class PakWheelsURLBuilder:

    def __init__(self):

        self.brand_map = {

            "Honda": "honda/72857",

            "Toyota": "toyota/33",

            "Suzuki": "suzuki/32",

            "Kia": "kia/83562",

            "Hyundai": "hyundai/111"

        }

    def build(self, intent):

        base_url = "https://www.pakwheels.com/used-cars"

        brand = intent.get("brand")

        budget = intent.get("budget")

        # -------------------------
        # BRAND URL
        # -------------------------

        if brand and brand in self.brand_map:

            base_url += f"/{self.brand_map[brand]}"

        else:

            base_url += "/search/-/"

        # -------------------------
        # PRICE FILTER
        # -------------------------

        if budget:

            base_url += f"?price_to={budget}"

        return base_url