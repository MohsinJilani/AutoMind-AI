import re


class PakWheelsParser:

    def parse(self, cars):

        parsed = []

        for car in cars:

            raw = car.get("raw_text", "")

            title = car.get("title", "Unknown Car")

            url = car.get("url", "")

            if not raw:
                continue

            # -------------------------
            # PRICE EXTRACTION
            # -------------------------

            price = 0

            raw_lower = raw.lower()

            # 30 lacs / 29.5 lacs
            lakh_match = re.search(
                r'(\d+(\.\d+)?)\s*lacs?',
                raw_lower
            )

            if lakh_match:

                try:

                    lakh_value = float(
                        lakh_match.group(1)
                    )

                    price = int(lakh_value * 100000)

                except:
                    price = 0

            else:

                # fallback numeric
                number_match = re.search(
                    r'([\d,]+)',
                    raw
                )

                if number_match:

                    try:

                        number = (
                            number_match.group(1)
                            .replace(",", "")
                        )

                        price = int(number)

                    except:
                        price = 0

            # -------------------------
            # YEAR EXTRACTION
            # -------------------------

            year = 2020

            year_match = re.search(r'20\d{2}', raw)

            if year_match:

                try:
                    year = int(year_match.group())
                except:
                    pass

            # -------------------------
            # CITY EXTRACTION
            # -------------------------

            city = "Pakistan"

            cities = [
                "Islamabad",
                "Lahore",
                "Karachi",
                "Rawalpindi",
                "Peshawar",
                "Faisalabad"
            ]

            for c in cities:

                if c.lower() in raw.lower():

                    city = c
                    break

            # -------------------------
            # FILTER BAD DATA
            # -------------------------

            if price < 500000:
                continue

            parsed.append({

                "title": title,

                "price": price,

                "mileage": 50000,

                "year": year,

                "city": city,

                "url": url

            })

        print(f"\n✅ Parsed Structured Cars: {len(parsed)}")

        return parsed