from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class SimilarityEngine:
    def __init__(self, threshold=0.70):
        self.threshold = threshold

    @staticmethod
    def text(event):
        return f"{event.title}. {event.abstract}".strip()

    def compare(self, incoming, previous):
        docs = [self.text(previous), self.text(incoming)]
        if not any(docs):
            return 0.0
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1,2))
        try:
            matrix = vectorizer.fit_transform(docs)
            score = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
        except ValueError:
            score = 0.0
        return round(score, 4)

    def all_scores(self, incoming, previous):
        return [
            {"document_id": p.id, "similarity": self.compare(incoming, p),
             "conflict": self.compare(incoming, p) >= self.threshold}
            for p in previous
        ]
