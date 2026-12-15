"""Operation Genesis Warpaints Fanatic studio palette. See cad/README.md."""

# Flat sRGB references, indexed by the product codes in the BOM.
PAINTS = {
    "WP3098": ("Burning Ore", "F5582C"),
    "WP3013": ("Night Sky", "304358"),
    "WP3001": ("Matt Black", "000000"),
    "WP3011": ("Brainmatter Beige", "DEDBD3"),
    "WP3193": ("Gun Metal", "4F5053"),
    "WP3186": ("True Brass", "635D58"),
    "WP3030": ("Bright Sapphire", "84CEF0"),
}
# The metal flakes reflect the studio lights, unlike flat RGB chips.
# Use warmer brass, brighter steel and deep orange under the softboxes.
STUDIO = {"WP3186": "D89944", "WP3193": "939699", "WP3098": "D04D09"}
SWATCHES = {name: STUDIO.get(code, colour) for code, (name, colour) in PAINTS.items()}

FINISHES = {
    "black": ("Matt Black", 0.0, 0.88),
    "rubber": ("Matt Black", 0.0, 0.72),
    "shadow": ("Matt Black", 0.0, 0.81),
    "orange": ("Burning Ore", 0.0, 0.58),
    "red": ("Burning Ore", 0.0, 0.58),
    "armour": ("Night Sky", 0.0, 0.50),
    "bone": ("Brainmatter Beige", 0.0, 0.52),
    "light": ("Brainmatter Beige", 0.0, 0.29),
    "steel": ("Gun Metal", 0.73, 0.41),
    "brass": ("True Brass", 0.76, 0.35),
    "glass": ("Bright Sapphire", 0.0, 0.28),
}
MIXES = {
    "iron": ("Matt Black", "Gun Metal", 0.30, 0.36, 0.49),
    "ash": ("Matt Black", "Brainmatter Beige", 0.47, 0.0, 0.76),
    "dust": ("Matt Black", "Brainmatter Beige", 0.32, 0.0, 0.80),
    "earth": ("Matt Black", "True Brass", 0.45, 0.09, 0.78),
    "leather": ("Matt Black", "Burning Ore", 0.34, 0.0, 0.65),
}


def palette():
    for role, (paint, metallic, roughness) in FINISHES.items():
        yield role, (SWATCHES[paint], metallic, roughness)
    for role, (first, second, weight, metallic, roughness) in MIXES.items():
        a, b = (bytes.fromhex(SWATCHES[name]) for name in (first, second))
        colour = bytes(round(x + weight * (y - x)) for x, y in zip(a, b))
        yield role, (colour.hex().upper(), metallic, roughness)


def label(role):
    if role in FINISHES:
        return FINISHES[role][0]
    a, b = MIXES[role][:2]
    return f"{a} + {b}"
