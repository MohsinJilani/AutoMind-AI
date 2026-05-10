from ai.ranking_engine.recommendation_ranker import RecommendationRanker

cars = [

    {
        "title": "Honda Civic",
        "price": 3200000,
        "mileage": 60000,
        "year": 2020
    },

    {
        "title": "Toyota Corolla",
        "price": 2800000,
        "mileage": 40000,
        "year": 2021
    },

    {
        "title": "Suzuki Alto",
        "price": 1800000,
        "mileage": 30000,
        "year": 2022
    }
]

ranker = RecommendationRanker()

results = ranker.rank_cars(cars)

for car in results:

    print(car)