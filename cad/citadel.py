"""Six-pot digital paint study. See cad/README.md for the swatch sources."""

# sRGB display approximations. These are not reflectance measurements.
SWATCHES = {
    "Abaddon Black": "000000",
    "Troll Slayer Orange": "F16C23",
    "Wraithbone": "DBD1B2",
    "Leadbelcher": "969696",
    "Retributor Armour": "EDC169",
    "Lothern Blue": "3394C3",
}

# Paint, metallic response, roughness. No light sources inside painted details.
FINISHES = {
    "black": ("Abaddon Black", 0.0, 0.88),
    "rubber": ("Abaddon Black", 0.0, 0.72),
    "shadow": ("Abaddon Black", 0.0, 0.81),
    "orange": ("Troll Slayer Orange", 0.0, 0.46),
    "red": ("Troll Slayer Orange", 0.0, 0.41),
    "bone": ("Wraithbone", 0.0, 0.52),
    "light": ("Wraithbone", 0.0, 0.29),
    "steel": ("Leadbelcher", 0.73, 0.41),
    "brass": ("Retributor Armour", 0.76, 0.35),
    "glass": ("Lothern Blue", 0.0, 0.28),
}

# Interpolate display colours for the secondary tones. The weights are for
# the render only and should not be interpreted as physical pigment ratios.
MIXES = {
    "armour": ("Abaddon Black", "Wraithbone", 0.26, 0.0, 0.48),
    "iron": ("Abaddon Black", "Leadbelcher", 0.30, 0.36, 0.49),
    "ash": ("Abaddon Black", "Wraithbone", 0.47, 0.0, 0.76),
    "dust": ("Abaddon Black", "Wraithbone", 0.32, 0.0, 0.80),
    "earth": ("Abaddon Black", "Retributor Armour", 0.45, 0.09, 0.78),
    "leather": ("Abaddon Black", "Troll Slayer Orange", 0.34, 0.0, 0.65),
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
