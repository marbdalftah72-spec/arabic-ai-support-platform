"""TF-IDF vectorizer + cosine search, implemented from scratch (stdlib only)."""
import math
from collections import Counter
from dataclasses import dataclass

from .normalize import tokenize


@dataclass
class SearchHit:
    index: int
    score: float
    matched_terms: list[str]


class TfidfIndex:
    """Sublinear TF, smoothed IDF, L2-normalized sparse vectors."""

    def __init__(self) -> None:
        self.documents: list[str] = []
        self.vocabulary: dict[str, int] = {}
        self.idf: dict[str, float] = {}
        self.vectors: list[dict[str, float]] = []
        self._doc_tokens: list[list[str]] = []

    def fit(self, documents: list[str]) -> "TfidfIndex":
        self.documents = list(documents)
        self._doc_tokens = [tokenize(d) for d in self.documents]
        df: Counter[str] = Counter()
        for tokens in self._doc_tokens:
            df.update(set(tokens))
        n = len(self.documents)
        self.vocabulary = {term: i for i, term in enumerate(sorted(df))}
        # Smoothed IDF: rare terms weigh more, unseen terms never divide by 0.
        self.idf = {t: math.log((1 + n) / (1 + c)) + 1.0 for t, c in df.items()}
        self.vectors = [self._vectorize_tokens(t) for t in self._doc_tokens]
        return self

    def _vectorize_tokens(self, tokens: list[str]) -> dict[str, float]:
        counts = Counter(t for t in tokens if t in self.idf)
        vec = {
            term: (1.0 + math.log(count)) * self.idf[term]
            for term, count in counts.items()
        }
        norm = math.sqrt(sum(v * v for v in vec.values()))
        if norm == 0:
            return {}
        return {term: v / norm for term, v in vec.items()}

    def transform(self, text: str) -> dict[str, float]:
        return self._vectorize_tokens(tokenize(text))

    @staticmethod
    def cosine(a: dict[str, float], b: dict[str, float]) -> float:
        if not a or not b:
            return 0.0
        if len(a) > len(b):
            a, b = b, a
        return sum(v * b.get(term, 0.0) for term, v in a.items())

    def search(self, query: str, top_k: int = 5, min_score: float = 0.0) -> list[SearchHit]:
        qvec = self.transform(query)
        if not qvec:
            return []
        hits = []
        for i, dvec in enumerate(self.vectors):
            score = self.cosine(qvec, dvec)
            if score > min_score:
                matched = sorted(set(qvec) & set(dvec),
                                   key=lambda t: qvec[t] * dvec[t], reverse=True)
                hits.append(SearchHit(i, round(score, 6), matched))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]

    def explain(self, query: str, index: int) -> list[tuple[str, float]]:
        """Per-term contribution to the cosine score (auditability)."""
        qvec = self.transform(query)
        dvec = self.vectors[index] if 0 <= index < len(self.vectors) else {}
        pairs = [(t, qvec[t] * dvec[t]) for t in qvec if t in dvec]
        return sorted(pairs, key=lambda p: p[1], reverse=True)

    def __len__(self) -> int:
        return len(self.documents)
