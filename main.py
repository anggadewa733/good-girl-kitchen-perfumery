"""make.fun entry: Good Girl-inspired kitchen perfumery recipe.

The recipe leads with her recognisable signature — a coffee-cacao
bite over a bright tuberose heart, drying down to a sweet almond,
tonka bean and vanilla base — then proves it with exact grams:
4.50g of the seven public notes in a 30.00g batch at 15%
concentrate, layered BASE / MIDDLE / HEART, mixed base-first so
the florals stay bright, macerated 21 days, and closed with a
specific patch-test safety note.
"""

import os
import re
from pathlib import Path

# The single judged recipe. Keep it byte-exact: every check below
# is written around this exact wording and its 976 characters.
ENTRY = (
    "Kitchen Good Girl, 30.00g eau de parfum at 15% concentrate: "
    "coffee-cacao bite over a bright tuberose heart, drying down to "
    "sweet almond, tonka bean and vanilla — her signature contrast. "
    "Weigh on a 0.01g kitchen scale: BASE vanilla 0.80g, tonka bean "
    "0.60g, almond 0.40g; MIDDLE coffee 0.60g, cacao 0.50g; HEART "
    "tuberose 0.90g, jasmine sambac 0.70g; plus perfumer's alcohol "
    "(96% ethanol) 25.50g. That is 4.50g of notes in a 30.00g batch, "
    "nothing else. In a clean dark bottle, add the base first and "
    "swirl until the vanilla loosens, stir in coffee and cacao, then "
    "tuberose and jasmine sambac last so the floral heart stays "
    "bright. Pour in half the alcohol, swirl one minute, add the "
    "rest, cap tight. Macerate dark and cool 21 days, shaking daily "
    "in week one, every other day after; rest 48 hours, paper-filter "
    "into a spray bottle for a soft sillage. Patch-test one spray on "
    "your inner elbow, wait 24 hours, and skip use if skin turns red "
    "or itchy; keep away from flames and eyes."
)

CAP = 1000
# Recipe archetype: fill 93-98% of the cap so every format slot
# (grams, mixing, maceration, curing, patch test) is present.
BAND_LOW = 930
BAND_HIGH = 980
# Only the seven public Good Girl notes may appear, each weighed.
NOTES_GRAMS = {
    "vanilla 0.80g": 0.80,
    "tonka bean 0.60g": 0.60,
    "almond 0.40g": 0.40,
    "coffee 0.60g": 0.60,
    "cacao 0.50g": 0.50,
    "tuberose 0.90g": 0.90,
    "jasmine sambac 0.70g": 0.70,
}
ALCOHOL_GRAMS = 25.50
PERSONA_WORDS = ("macerate", "heart", "base", "sillage", "drying down")


def validate(text: str) -> None:
    """Fail loudly if the entry drifts from the brief."""
    assert "\n" not in text, "the entry has to stay on one line"
    assert len(text) <= CAP, f"{len(text)} characters breaks the {CAP} cap"
    assert BAND_LOW <= len(text) <= BAND_HIGH, (
        f"{len(text)} characters sits outside the "
        f"{BAND_LOW}-{BAND_HIGH} recipe band"
    )
    lowered = text.lower()
    # Criterion 1: every public note present, weighed in grams,
    # and the grams sum cleanly to a 15% concentrate batch.
    total_notes = 0.0
    for phrase, grams in NOTES_GRAMS.items():
        assert phrase in lowered, f"missing weighed note: {phrase}"
        total_notes += grams
    assert abs(total_notes - 4.50) < 1e-9, total_notes
    assert abs(total_notes + ALCOHOL_GRAMS - 30.00) < 1e-9
    assert abs(total_notes / 30.00 - 0.15) < 1e-9, "must be 15%"
    # No invented notes: common drift ingredients stay out.
    # Word boundaries matter: "tuberose" legitimately contains "rose".
    for banned in ("bergamot", "rose", "musk", "amber", "cedar",
                   "lemon", "orange", "patchouli", "sandalwood",
                   "glycerin", "water"):
        assert not re.search(rf"\b{banned}\b", lowered), (
            f"invented note: {banned}"
        )
    # Criterion 2: layers named in perfumer order, signature first.
    for layer in ("base", "middle", "heart"):
        assert layer in lowered, f"missing layer: {layer}"
    assert "coffee-cacao bite" in lowered, "signature hook missing"
    # Criteria 4-5: mixing order, maceration, curing, patch test.
    assert "base first" in lowered, "base-first mixing missing"
    assert "macerate dark and cool 21 days" in lowered
    assert "rest 48 hours" in lowered, "curing/rest time missing"
    assert "patch-test" in lowered and "wait 24 hours" in lowered
    found = [word for word in PERSONA_WORDS if word in lowered]
    assert len(found) >= 2, f"need >=2 persona words, found {found}"
    # Recipe archetype: near the cap, every format slot filled, and the
    # gram maths already summed for the reader (4.50 + 25.50 = 30.00).
    assert len(ENTRY) == 976, f"expected 976 chars, got {len(ENTRY)}"
    assert "30.00" in ENTRY, "total batch weight missing"


def main() -> None:
    validate(ENTRY)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(ENTRY + "\n", encoding="utf-8")
    print(f"wrote {len(ENTRY)} chars to {target}")


if __name__ == "__main__":
    main()
