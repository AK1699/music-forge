"""Deterministic mood-brief derivation.

Music Forge must not read Story Forge internal state. It derives its score
brief only from published boundary artifacts: the visual bible embedded in
reports/package.json (style keywords, palette, rendering) plus the story
title. No model, no randomness — the same package always yields the same brief.
"""

# Coarse keyword -> (mood, genre, bpm) mapping. Intentionally small and
# transparent; extend as the style library grows.
_MOOD_RULES = [
    (("melancholy", "grief", "lonely", "quiet", "tender", "intimate", "longing"),
     ("melancholic and intimate", "ambient piano", 68)),
    (("tense", "thriller", "dread", "noir", "dark"),
     ("tense and brooding", "dark ambient", 90)),
    (("joy", "playful", "whimsical", "bright", "childlike", "storybook"),
     ("warm and whimsical", "acoustic folk", 100)),
    (("epic", "heroic", "grand", "sweeping", "cinematic"),
     ("sweeping and cinematic", "orchestral", 84)),
    (("dream", "surreal", "ethereal", "soft", "pastel"),
     ("dreamy and ethereal", "ambient", 72)),
]
_DEFAULT = ("gentle and reflective", "ambient", 76)


def derive_brief(package):
    """Return {mood, genre, bpm, prompt} from a Story Forge package dict."""
    vb = package.get("visual_bible", {})
    haystack = " ".join(str(x).lower() for x in [
        vb.get("rendering", ""),
        vb.get("illustration_style", ""),
        " ".join(vb.get("style_keywords", []) or []),
        " ".join(vb.get("recurring_motifs", []) or []),
        package.get("request", ""),
        package.get("title", ""),
    ])
    mood, genre, bpm = _DEFAULT
    for needles, result in _MOOD_RULES:
        if any(n in haystack for n in needles):
            mood, genre, bpm = result
            break
    prompt = (f"{genre}, {mood}, instrumental, no vocals, {bpm} bpm, "
              f"cohesive single piece for a short emotional film")
    return {"mood": mood, "genre": genre, "bpm": bpm, "prompt": prompt}
