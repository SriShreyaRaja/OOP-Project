"""Member 4: explainable TF-IDF / cosine-similarity duplicate detection.

Uses the existing domain text normalizer, which removes common words and
normalizes synonyms such as 'failing' -> 'outage'. Only currently open incidents
are considered as matches. No external ML library or network call is needed.
"""

from __future__ import annotations

import math
from collections import Counter

from itsm.domain import text
from itsm.domain.intelligence import DuplicateDetector, Match


class TfIdfDuplicateDetector(DuplicateDetector):
    """Find likely duplicates using a per-search TF-IDF vocabulary.

    `tokens` provides a set, so TF is binary (1 if the term appears); IDF is
    log((N + 1) / (df + 1)) + 1, with the incoming report in the corpus too.
    Scores are cosine similarities in [0, 1].
    """

    def __init__(self, threshold: float = 0.25):
        if not 0.0 <= threshold <= 1.0:
            raise ValueError("threshold must be between 0 and 1")
        self.threshold = threshold

    @staticmethod
    def _terms(incident) -> set[str]:
        return text.tokens(f"{incident.title} {incident.description}")

    def find_duplicates(self, incident, candidates: list) -> list[Match]:
        valid = [c for c in candidates if c.incident_id != incident.incident_id and c.is_open]
        if not valid:
            return []

        terms = [self._terms(incident)] + [self._terms(c) for c in valid]
        if not terms[0]:
            return []

        num_docs = len(terms)
        document_frequency = Counter(word for document in terms for word in document)
        idf = {word: math.log((num_docs + 1) / (freq + 1)) + 1.0
               for word, freq in document_frequency.items()}
        lengths = [math.sqrt(sum(idf[word] ** 2 for word in document)) for document in terms]
        if lengths[0] == 0:
            return []

        matches = []
        for index, other in enumerate(valid, start=1):
            if lengths[index] == 0:
                continue
            dot_product = sum(idf[word] ** 2 for word in terms[0] & terms[index])
            score = min(1.0, dot_product / (lengths[0] * lengths[index]))
            if score >= self.threshold:
                matches.append(Match(other.incident_id, round(score, 3),
                                     "TF-IDF cosine similarity"))
        return sorted(matches, key=lambda match: (-match.score, match.incident_id))
