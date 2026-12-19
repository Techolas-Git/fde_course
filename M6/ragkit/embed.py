"""Embedding models behind one small interface: embed(list_of_texts) -> numpy array (n, dim), rows of length 1.

Three providers:
  course  - CourseEmbedder: TF-IDF (words + character pieces) squeezed to 128 numbers with LSA.
            Runs anywhere with scikit-learn, no download, no key. Good enough to learn with.
            It only knows the words it was fitted on, and it does NOT understand Malayalam meaning.
  openai  - a hosted embedding API (text-embedding-3-small, 1536 numbers). Needs OPENAI_API_KEY.
  bge-m3  - an open multilingual model (BAAI/bge-m3, 1024 numbers, MIT licence, 100+ languages).
            Needs `pip install sentence-transformers` and a one-time ~2.3 GB download.

Every embedder has a model_id. Store it with every chunk, and refuse to search with a different one:
vectors from two different models are not comparable.
"""
import hashlib, os, pickle
import numpy as np


def normalise(x):
    x = np.asarray(x, dtype=np.float32)
    n = np.linalg.norm(x, axis=1, keepdims=True)
    n[n == 0] = 1
    return x / n


def cosine(a, b):
    """Cosine similarity between two 1-D vectors: 1 = same direction, 0 = unrelated."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))


class CourseEmbedder:
    provider = "course"

    def __init__(self, dim=128):
        self.dim_target = dim
        self.model_id = None

    def fit(self, texts):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
        from scipy.sparse import hstack
        self.words = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=1, stop_words="english")
        self.chars = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True, min_df=1)
        X = hstack([self.words.fit_transform(texts), 0.5 * self.chars.fit_transform(texts)]).tocsr()
        k = min(self.dim_target, X.shape[0] - 1, X.shape[1] - 1)
        self.svd = TruncatedSVD(n_components=k, random_state=22).fit(X)
        self.dim = k
        h = hashlib.sha256("\n".join(texts).encode()).hexdigest()[:8]
        self.model_id = f"course-lsa-{k}-{h}"
        return self

    def embed(self, texts):
        from scipy.sparse import hstack
        X = hstack([self.words.transform(texts), 0.5 * self.chars.transform(texts)]).tocsr()
        return normalise(self.svd.transform(X))

    def save(self, path):
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        pickle.dump(self, open(path, "wb"))

    @staticmethod
    def load(path):
        return pickle.load(open(path, "rb"))


class MeaningEmbedder(CourseEmbedder):
    """Course embedder for M6.06+: whole words only, squeezed hard to 16 numbers.

    Squeezing so hard keeps the TOPIC of a text and drops rare exact words. So it behaves like a real meaning
    model on our small corpus: it finds paraphrases ("doctor's note" ~ "medical certificate") but blurs exact codes
    (FN-03, 12B, LTA), which is exactly why M6.07 adds keyword search. Offline, no key, no download.
    """
    provider = "course-meaning"

    def __init__(self, dim=16):
        super().__init__(dim)

    def fit(self, texts):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD
        self.words = TfidfVectorizer(sublinear_tf=True, stop_words="english", token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]+\b")
        X = self.words.fit_transform(texts)
        self.svd = TruncatedSVD(n_components=self.dim_target, random_state=22).fit(X)
        self.dim = self.dim_target
        h = hashlib.sha256("\n".join(texts).encode()).hexdigest()[:8]
        self.model_id = f"course-meaning-{self.dim}-{h}"
        return self

    def embed(self, texts):
        return normalise(self.svd.transform(self.words.transform(texts)))


class OpenAIEmbedder:
    """Hosted API. Sends texts in batches (fewer HTTP calls, faster, same price)."""
    provider = "openai"

    def __init__(self, model="text-embedding-3-small", batch=100):
        self.model, self.batch = model, batch
        self.model_id = f"openai-{model}"
        self.dim = 1536 if model.endswith("small") else 3072

    def embed(self, texts):
        import requests
        key = os.environ["OPENAI_API_KEY"]
        out = []
        for i in range(0, len(texts), self.batch):
            r = requests.post("https://api.openai.com/v1/embeddings", timeout=60,
                              headers={"Authorization": f"Bearer {key}"},
                              json={"model": self.model, "input": texts[i:i + self.batch]})
            r.raise_for_status()
            out += [d["embedding"] for d in sorted(r.json()["data"], key=lambda d: d["index"])]
        return normalise(out)


class BgeM3Embedder:
    """Open multilingual model, runs on your laptop CPU (slow-ish) or a GPU."""
    provider = "bge-m3"

    def __init__(self, name="BAAI/bge-m3"):
        from sentence_transformers import SentenceTransformer
        self.m = SentenceTransformer(name)
        self.model_id = f"st-{name}"
        self.dim = self.m.get_sentence_embedding_dimension()

    def embed(self, texts):
        return normalise(self.m.encode(texts, batch_size=32, normalize_embeddings=True))


def get_embedder(name="course", fit_texts=None, path=None):
    if name == "course":
        if path and os.path.exists(path):
            return CourseEmbedder.load(path)
        e = CourseEmbedder().fit(fit_texts)
        if path:
            e.save(path)
        return e
    if name == "course-meaning":
        if path and os.path.exists(path):
            return MeaningEmbedder.load(path)
        e = MeaningEmbedder().fit(fit_texts)
        if path:
            e.save(path)
        return e
    if name == "openai":
        return OpenAIEmbedder()
    if name == "bge-m3":
        return BgeM3Embedder()
    raise ValueError(f"unknown embedder {name}")
