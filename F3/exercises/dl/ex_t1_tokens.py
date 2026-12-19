"""T1 · Count tokens in three languages and work out the cost difference.
TODO 1: count tokens for these with the course mini-tokenizer (common/mini_bpe.py, 400 merges on data/bpe_training_english.txt).
TODO 2: if a bot handles 1,500 of these messages a day for 30 days, at an EXAMPLE price of ₹250 per million tokens,
        what does each language cost per month?
TODO 3 (Colab, internet): count again with a real tokenizer (see the tokens_embeddings notebook). Same ranking? Same ratio?"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from common.mini_bpe import MiniBPE
SENTENCES = {
    "English": "Is the white Swift still available?",
    "Manglish": "White Swift ippozhum available aano?",
    "Malayalam": "വെള്ള സ്വിഫ്റ്റ് ഇപ്പോഴും ലഭ്യമാണോ?",
}
