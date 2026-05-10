from ai.ranking_engine.feature_extractor import FeatureExtractor
from ai.ranking_engine.scoring_engine import ScoringEngine

class RecommendationRanker:

    def __init__(self):

        self.extractor = FeatureExtractor()

        self.scorer = ScoringEngine()

    def rank_cars(self, cars):

        ranked_cars = []

        for car in cars:

            features = self.extractor.extract_features(car)

            score = self.scorer.calculate_score(features)

            car["score"] = score

            ranked_cars.append(car)

        ranked_cars.sort(
            key=lambda x: x["score"],
            reverse=True
        )

        return ranked_cars[:3]