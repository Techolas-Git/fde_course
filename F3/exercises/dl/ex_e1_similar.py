"""E1 · Which two sentences in data/sentences10_ex.txt mean the most similar thing?
Part A (runs anywhere): TF-IDF (F3.17) + cosine similarity. Print the top 3 pairs.
Part B (Colab, internet): sentence embeddings with sentence-transformers (see the tokens_embeddings notebook). Print the top 3 pairs.
TODO: compare A and B. Which one finds 'flight delayed' ~ 'plane leaves later'? Why?"""
from pathlib import Path
sentences = Path(__file__).resolve().parent.joinpath("..", "..", "data", "sentences10_ex.txt").read_text().strip().split("\n")
for i, s in enumerate(sentences, 1):
    print(i, s)
