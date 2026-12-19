"""Build the course-made datasets (no real customer data). Fixed seed, so everyone gets the same files.

    python3 finetune/make_datasets.py

reviews_{train,val,test}.jsonl  product reviews, English + Manglish, label: positive | negative | neutral
messages_{train,val,test}.jsonl customer messages for the optional intent lab,
                                 label: order_status | return_refund | complaint | product_question | other
"""
import json, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
R = random.Random(17)
PRODUCTS = ["banana chips", "pepper", "cardamom", "Munnar tea", "filter coffee", "kasavu saree", "mango pickle",
            "halwa", "coconut oil", "honey", "set mundu", "fish pickle", "masala chai", "jackfruit chips", "matta rice"]

EN = {
    "positive": ["The {p} is excellent, fresh and well packed.", "Loved the {p}. Will order again.",
                 "Really good {p}, tastes just like home.", "Great quality {p} and fast delivery to Thrissur.",
                 "The {p} was worth every rupee.", "Superb {p}! My mother in Kollam liked it too.",
                 "Five stars for the {p}, very fresh.", "Happy with the {p}. Good smell and taste.",
                 "Best {p} I have bought online.", "Lovely {p}, arrived a day early."],
    "negative": ["The {p} was stale and the pack was torn.", "Very disappointed with the {p}.",
                 "The {p} tasted old. Not buying again.", "Bad {p}, half the packet was broken.",
                 "The {p} smelled strange. Waste of money.", "Poor quality {p} for this price.",
                 "Worst {p}. Delivery was also late by a week.", "The {p} arrived damaged and nobody replied.",
                 "Too salty, the {p} was not good at all.", "The {p} was nothing like the photo."],
    "neutral": ["The {p} is okay, nothing special.", "Average {p}. Delivery took 4 days.",
                "The {p} is fine for the price.", "Got the {p}. Have not opened it yet.",
                "The {p} is as described.", "Normal {p}, same as the local shop.",
                "The {p} is alright. Packing could be better, taste is fine.", "The {p} came on time. It is ok.",
                "Ordered the {p} for a gift, can't say about taste.", "Decent {p}, a bit costly."],
}
ML = {   # Manglish: Malayalam written in English letters
    "positive": ["{p} adipoli aanu, nalla fresh.", "{p} kollam, ini um vaangum.", "Super {p}, veetile pole taste.",
                 "{p} nalla quality, delivery um fast aayirunnu.", "Ente amma kku {p} valare ishtapettu.",
                 "{p} poli saanam, paisa muthal.", "Nalla manam ulla {p}, thanks Nila Kart.",
                 "{p} kidilan, packing um nannayittund.", "Ithrem nalla {p} aadyamaayitta kittunne.",
                 "{p} sooper aanu, theernnu poyi."],
    "negative": ["{p} pazhaya saadhanam pole, kollilla.", "{p} mosham aayirunnu, packet keerri.",
                 "Ee {p} pora, waste of money.", "{p} vaangiyathu nashtam aayi.", "{p} nalla chalippu manam, kollilla.",
                 "{p} pottiya avasthayil aanu vannathu, reply um illa.", "{p} vallatha uppu, kazhikkan pattilla.",
                 "Photo il kandathu pole alla {p}, pattichu.", "{p} late aayi vannu, quality um mosham.",
                 "Ini {p} order cheyyilla, valare mosham."],
    "neutral": ["{p} kuzhappamilla, special onnum illa.", "{p} okke aanu, delivery 4 divasam eduthu.",
                "{p} price nu ok aanu.", "{p} kitti, ithuvare thurannilla.", "{p} photo il ullathu pole thanne.",
                "Naatile kadayile {p} pole thanne.", "{p} kuzhappamilla, packing kurachu koode nannakkam.",
                "{p} samayathinu vannu, ok aanu.", "Gift kodukkan vaangiya {p}, taste ariyilla.",
                "{p} nallathaanu pakshe kurachu vila kooduthal."],
}
INTENTS = {
    "order_status": ["Where is my order {o}?", "Ente order {o} evide ethi?", "My {p} order hasn't come yet.",
                     "When will {o} be delivered?", "{o} track cheyyan pattunnilla.", "Has my parcel shipped?",
                     "Order {o} innu varumo?", "It says shipped 5 days ago, still nothing."],
    "return_refund": ["I want to return the {p}.", "{p} return cheyyanam, engane?", "When will I get my refund for {o}?",
                      "Refund innum vannilla, order {o}.", "Can I exchange the {p} for another size?",
                      "How do I send back the {p}?", "Paisa thirichu tharumo? {p} ishtapettilla.", "Return pickup eppol varum?"],
    "complaint": ["The {p} arrived broken. Very bad service.", "{p} pottiya nilayil aanu kittiyathu!",
                  "Your delivery person was rude.", "Wrong item sent instead of {p}.", "Ningalude service valare mosham.",
                  "I was charged twice for {o}.", "{p} pazhayathaanu, ithu sheriyalla.", "Nobody answers on WhatsApp."],
    "product_question": ["Is the {p} organic?", "{p} il preservatives undo?", "How much does the {p} weigh?",
                         "Is the {p} fried in coconut oil?", "{p} ethra naal irikkum?", "Do you have the {p} in a bigger pack?",
                         "Kasavu saree il blouse piece undo?", "What is the price of the {p}?"],
    "other": ["Do you have a shop in Kochi?", "Are you hiring delivery staff?", "Can I sell my products on Nila Kart?",
              "Ningalude office evide aanu?", "Happy Onam to your team!", "Can I pay with a gift card?",
              "Is the app available on iPhone?", "Ningal Sunday open aano?", "Do you sell {p} wholesale to shops?",
              "Can you write a blog about {p} recipes?", "Ente friend nu Nila Kart il job venam.", "Who supplies your {p}?",
              "Your {p} ad on Instagram was nice!", "Do you sponsor college fests?", "Can I visit the {p} farm?",
              "Ningal {p} export cheyyunnundo?"],
}


CITIES = ["Thrissur", "Kollam", "Kozhikode", "Kannur", "Palakkad", "Kottayam", "Alappuzha", "Kochi"]
SENT = {  # sentiment phrases: these carry the label
    "en": {"positive": ["excellent", "really fresh", "loved it", "great quality", "worth every rupee", "superb", "very tasty", "the best I have bought"],
           "negative": ["stale", "very disappointing", "bad quality", "broken and old", "a waste of money", "the worst", "far too salty", "not as shown in the photo"],
           "neutral": ["okay", "average", "fine for the price", "as described", "nothing special", "alright", "decent", "the same as the local shop"]},
    "manglish": {"positive": ["adipoli", "kollam", "super aanu", "nalla fresh", "poli saanam", "kidilan", "nalla taste", "paisa muthal"],
                 "negative": ["mosham", "kollilla", "pora", "pazhaya saadhanam", "waste aayi", "valare mosham", "pottiyirunnu", "chalippu manam"],
                 "neutral": ["kuzhappamilla", "ok aanu", "average aanu", "price nu ok", "special onnum illa", "photo pole thanne", "sadharana", "theekkedilla"]},
}
FRAMES = {  # sentence patterns: these carry NO label. The last pattern is kept for the test set only.
    "en": ["The {p} was {s}.", "{s}! The {p} reached {c} in 2 days.", "Ordered {p} last week. {s}.", "Gift for my sister: {p}, {s}."],
    "manglish": ["{p} {s}.", "{p} {s}, {c} il 2 divasam kondu vannu.", "Kazhinja aazhcha {p} vaangi, {s}.", "Chechikku gift aayi vaangiya {p}: {s}."],
}


def reviews():
    rows = set()
    for label in ("positive", "negative", "neutral"):
        for _ in range(500):
            lang = "en" if R.random() < 0.5 else "manglish"
            k = R.randrange(len(FRAMES[lang]))
            t = FRAMES[lang][k].format(p=R.choice(PRODUCTS), s=R.choice(SENT[lang][label]), c=R.choice(CITIES))
            rows.add((t[0].upper() + t[1:], label, lang, k == len(FRAMES[lang]) - 1))
    rows = sorted(rows); R.shuffle(rows)
    return [{"text": t, "label": l, "lang": g, "_heldout": h} for t, l, g, h in rows]


def messages():
    rows = set()
    for label, tpl in INTENTS.items():
        for _ in range(140):
            t = R.choice(tpl).format(p=R.choice(PRODUCTS), o=f"NK-{R.randint(40000, 59999)}")
            rows.add((t, label))
    rows = sorted(rows); R.shuffle(rows)
    return [{"text": t, "label": l} for t, l in rows]


def split(rows, name, test=0.2, val=0.1):
    """Reviews: the test set uses sentence patterns the model never saw in training (held out),
    which is closer to real life than testing on near-copies of the training data."""
    if "_heldout" in rows[0]:
        held = [r for r in rows if r.pop("_heldout")]
        rest = [r for r in rows if r not in held]
        nv = int(len(rest) * 0.12)
        parts = {"test": held, "val": rest[:nv], "train": rest[nv:]}
    else:
        n = len(rows); nt, nv = int(n * test), int(n * val)
        parts = {"test": rows[:nt], "val": rows[nt:nt + nv], "train": rows[nt + nv:]}
    os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
    for k, v in parts.items():
        with open(os.path.join(HERE, "data", f"{name}_{k}.jsonl"), "w") as f:
            f.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in v)
    from collections import Counter
    print(name, {k: len(v) for k, v in parts.items()}, dict(Counter(r["label"] for r in rows)))


if __name__ == "__main__":
    split(reviews(), "reviews")
    split(messages(), "messages")
