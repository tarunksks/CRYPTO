import math
from collections import Counter

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Top 50 common English digrams (Playfair-inspired frequencies)
COMMON_DIGRAMS = {
    "th",
    "he",
    "in",
    "er",
    "an",
    "re",
    "ed",
    "on",
    "es",
    "st",
    "en",
    "at",
    "to",
    "nt",
    "ha",
    "nd",
    "ou",
    "ea",
    "ng",
    "as",
    "or",
    "ti",
    "is",
    "et",
    "al",
    "te",
    "se",
    "hi",
    "of",
    "le",
    "ve",
    "co",
    "me",
    "de",
    "ch",
    "ri",
    "ro",
    "ic",
    "ne",
    "ra",
    "it",
    "ar",
    "ta",
    "la",
    "sa",
    "si",
    "di",
    "yo",
    "wi",
}


def caesar_pattern_penalty(pw: str):
    """Detect alphabetic or numeric runs that follow a Caesar shift."""

    penalty = 0
    highlighted_parts = []
    lower_pw = pw.lower()
    i = 0
    n = len(lower_pw)

    while i < n:
        if not lower_pw[i].isalnum():
            i += 1
            continue

        start = i
        while i < n and lower_pw[i].isalnum():
            i += 1

        run = lower_pw[start:i]
        if len(run) < 3 or not (run.isalpha() or run.isdigit()):
            continue

        j = 0
        m = len(run)
        while j < m - 2:
            d = ord(run[j + 1]) - ord(run[j])
            if d == 0:
                j += 1
                continue

            length = 2
            k = j + 2
            while k < m and ord(run[k]) - ord(run[k - 1]) == d:
                length += 1
                k += 1

            if length >= 3:
                penalty += 20 * (length - 2)

                # record highlighted part (original case)
                orig_start = start + j
                orig_end = start + k
                highlighted_parts.append((orig_start, orig_end))
                j = k
            else:
                j += 1

    return penalty, highlighted_parts


def digram_ratio_penalty(pw: str):
    """Compute Playfair-style digram ratio penalty."""

    lower_pw = pw.lower()
    digrams = [
        lower_pw[i : i + 2]
        for i in range(len(lower_pw) - 1)
        if lower_pw[i].isalpha() and lower_pw[i + 1].isalpha()
    ]

    if not digrams:
        return 0.0

    common_count = sum(dg in COMMON_DIGRAMS for dg in digrams)
    ratio = common_count / len(digrams)
    return round(ratio * 100, 1)


def analyze_password(password: str):
    """Aggregate entropy, variety, Caesar and digram penalties into a score."""

    if not password:
        return {
            "score": 0,
            "label": "Empty",
            "strength_class": "danger",
            "caesar_penalty": 0,
            "digram_penalty": 0,
            "entropy": 0,
            "length": 0,
            "char_variety": 0,
            "highlighted": [],
        }

    length = len(password)
    caesar_pen, highlighted = caesar_pattern_penalty(password)
    digram_pen = digram_ratio_penalty(password)

    # base score (length coverage)
    score = length * 6

    # character variety bonus
    classes = 0
    if any(c.islower() for c in password):
        classes += 1
    if any(c.isupper() for c in password):
        classes += 1
    if any(c.isdigit() for c in password):
        classes += 1
    if any(not c.isalnum() for c in password):
        classes += 1
    score += classes * 12

    # Shannon entropy bonus
    counts = Counter(password)
    entropy = -sum((count / length) * math.log2(count / length) for count in counts.values())
    score += entropy * 5

    # penalties
    score -= caesar_pen * 2
    score -= digram_pen

    score = max(0, min(100, round(score, 1)))

    if score >= 80:
        label = "Strong"
        strength_class = "success"
    elif score >= 50:
        label = "Moderate"
        strength_class = "warning"
    else:
        label = "Weak"
        strength_class = "danger"

    return {
        "score": score,
        "label": label,
        "strength_class": strength_class,
        "caesar_penalty": caesar_pen,
        "digram_penalty": digram_pen,
        "entropy": round(entropy, 2),
        "length": length,
        "char_variety": classes,
        "highlighted": highlighted,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    password = data.get("password", "")
    result = analyze_password(password)
    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)

