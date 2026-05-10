from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Iterable

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity

from support.faq_data import DEFAULT_FAQ_DATA, FAQEntry


@dataclass(frozen=True)
class SupportResponse:
    answer: str
    intent: str
    domain: str
    confidence: float
    escalated: bool
    needs_human: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


class SupportBot:
    def __init__(self, knowledge_base: Iterable[FAQEntry] | None = None, confidence_threshold: float = 0.55):
        self.knowledge_base = tuple(knowledge_base or DEFAULT_FAQ_DATA)
        self.confidence_threshold = confidence_threshold
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), lowercase=True)
        self.classifier = LogisticRegression(max_iter=1000)
        self._intent_lookup = {entry.intent: entry for entry in self.knowledge_base}
        self._training_texts: list[str] = []
        self._training_labels: list[str] = []
        self._training_matrix = None
        self._train()

    def _train(self) -> None:
        for entry in self.knowledge_base:
            for example in entry.examples:
                self._training_texts.append(example)
                self._training_labels.append(entry.intent)

        self._training_matrix = self.vectorizer.fit_transform(self._training_texts)
        self.classifier.fit(self._training_matrix, self._training_labels)

    def classify(self, message: str) -> tuple[str, float]:
        features = self.vectorizer.transform([message])
        probabilities = self.classifier.predict_proba(features)[0]
        best_index = int(probabilities.argmax())
        return self.classifier.classes_[best_index], float(probabilities[best_index])

    def _nearest_example(self, message: str) -> tuple[str, float]:
        if self._training_matrix is None:
            return "", 0.0

        features = self.vectorizer.transform([message])
        similarities = cosine_similarity(features, self._training_matrix)[0]
        best_index = int(similarities.argmax())
        return self._training_labels[best_index], float(similarities[best_index])

    def respond(self, message: str) -> SupportResponse:
        similarity_intent, similarity_confidence = self._nearest_example(message)
        intent, confidence = self.classify(message)

        if similarity_confidence >= confidence:
            intent = similarity_intent or intent
            confidence = similarity_confidence

        entry = self._intent_lookup[intent]

        if confidence < self.confidence_threshold:
            return SupportResponse(
                answer=(
                    "I am not fully confident in the answer yet, so I am escalating this to a human support agent."
                ),
                intent=intent,
                domain=entry.domain,
                confidence=confidence,
                escalated=True,
                needs_human=True,
            )

        return SupportResponse(
            answer=entry.answer,
            intent=entry.intent,
            domain=entry.domain,
            confidence=confidence,
            escalated=False,
            needs_human=False,
        )

    def escalate(self, message: str, reason: str | None = None) -> dict[str, object]:
        response = self.respond(message)
        ticket_id = f"TKT-{abs(hash((message, reason))) % 10_000_000:07d}"

        return {
            "ticket_id": ticket_id,
            "status": "escalated",
            "intent": response.intent,
            "domain": response.domain,
            "confidence": response.confidence,
            "reason": reason or "support_request",
            "message": message,
            "instructions": "A human agent will review the request and follow up.",
        }
