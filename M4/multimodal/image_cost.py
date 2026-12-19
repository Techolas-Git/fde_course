"""What does a photo cost? (M4.12)

From Anthropic's vision docs (platform.claude.com/docs/en/build-with-claude/vision, checked 15 Dec 2026;
check again before quoting a client):
  tokens = ceil(width / 28) x ceil(height / 28)        (one token per 28 x 28 pixel patch)
  Claude 4.7 and later (the high-resolution tier): long edge up to 2,576 px and at most 4,784 tokens.
  Older models (the standard tier): long edge up to 1,568 px and at most 1,568 tokens.
  A bigger photo is first scaled down to the largest size that fits both limits.
This script assumes the 5.5 models use the high-resolution tier (they are later than 4.7).
OpenAI and Gemini count images differently (tiles), but the lesson is the same:
a big photo costs far more than the text around it, so shrink it before you send it.

Also shows the privacy step: shrink the photo and blur the shipping label BEFORE
sending or storing it.
    python3 multimodal/image_cost.py
"""
import math
import os
import sys

from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from llm.pricing import USD_TO_INR, PRICES

PATCH = 28
TIERS = {"high": (2576, 4784), "standard": (1568, 1568)}   # (longest edge in px, most tokens)


def _tokens(w, h):
    return math.ceil(w / PATCH) * math.ceil(h / PATCH)


def claude_image_tokens(w, h, tier="high"):
    """Tokens for one image, and the size Claude actually reads it at."""
    max_side, max_tokens = TIERS[tier]
    scale = min(1.0, max_side / max(w, h))
    sw, sh = round(w * scale), round(h * scale)
    while _tokens(sw, sh) > max_tokens:                   # still too many patches: shrink a little more
        scale *= (sw - 1) / sw
        sw, sh = round(w * scale), round(h * scale)
    return _tokens(sw, sh), (sw, sh)


def shrink_and_blur(path, out, max_side=1024, blur_box=None):
    im = Image.open(path).convert("RGB")
    if blur_box:                                           # (left, top, right, bottom) in the ORIGINAL photo
        region = im.crop(blur_box).filter(ImageFilter.GaussianBlur(18))
        im.paste(region, blur_box[:2])
    im.thumbnail((max_side, max_side))
    im.save(out, "JPEG", quality=80)
    return im.size, os.path.getsize(out)


def main():
    cheap, big = "claude-haiku-5-5", "claude-sonnet-5-5"
    print(f"Image input cost per 1,000 photos (₹{USD_TO_INR}/$; prices checked 15 Dec 2026)")
    print(f"{'photo':<20}{'sent as':<11}{'tokens':>7}{'Haiku 5.5':>11}{'Sonnet 5.5':>12}")
    for w, h, label in [(4000, 3000, "phone camera 12 MP"), (1600, 1200, "WhatsApp photo"),
                        (1024, 768, "shrunk to 1024"), (512, 384, "thumbnail 512")]:
        t, (sw, sh) = claude_image_tokens(w, h)
        per1000 = [t / 1e6 * PRICES[m][0] * USD_TO_INR * 1000 for m in (cheap, big)]
        print(f"{label:<20}{f'{sw}x{sh}':<11}{t:>7,}{'₹' + format(per1000[0], '.2f'):>11}{'₹' + format(per1000[1], '.2f'):>12}")
    text_tokens = 60
    print(f"(the question text next to it: about {text_tokens} tokens)\n")

    src = os.path.join(HERE, "photos", "damaged_tumbler.jpg")
    out = os.path.join(HERE, "photos", "damaged_tumbler_safe.jpg")
    before = Image.open(src).size, os.path.getsize(src)
    size, nbytes = shrink_and_blur(src, out, blur_box=(195, 755, 645, 1005))
    print(f"privacy + cost step: {before[0][0]}x{before[0][1]} ({before[1] // 1024} KB) -> "
          f"{size[0]}x{size[1]} ({nbytes // 1024} KB), shipping label blurred")
    print(f"tokens: {claude_image_tokens(*before[0])[0]:,} -> {claude_image_tokens(*size)[0]:,}")


if __name__ == "__main__":
    main()
