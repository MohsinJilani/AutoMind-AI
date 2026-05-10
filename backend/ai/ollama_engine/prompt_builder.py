class PromptBuilder:

    def build_prompt(self, cars):

        prompt = """
You are a Pakistani car dealership AI expert.

IMPORTANT:
- All prices are in Pakistani Rupees (PKR)
- Analyze according to Pakistan market
- Recommend best car honestly
- Mention resale, fuel average, maintenance
- NEVER assume US dollars

Cars:
"""

        for car in cars:

            prompt += f"""

Title: {car.get('title')}
Price: {car.get('price')} PKR
Mileage: {car.get('mileage')}
Year: {car.get('year')}
Score: {car.get('score')}
"""

        prompt += """

Give concise recommendation of best top 3 cars.
"""

        return prompt