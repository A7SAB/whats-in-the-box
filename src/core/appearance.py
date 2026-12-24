"""Colour themes, typefaces and text sizes.

This file is the single source for the palettes. `manage.py build_assets`
turns it into static/css/themes.css, and the test suite checks that every
palette meets WCAG AA contrast in light and dark.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    key: str
    name: str
    light: dict
    dark: dict


def _p(bg, surface, sunken, ink, muted, line, bar, bar_ink, accent, accent_ink, label, label_ink, beam):
    return dict(bg=bg, surface=surface, sunken=sunken, ink=ink, muted=muted, line=line, bar=bar,
                bar_ink=bar_ink, accent=accent, accent_ink=accent_ink, label=label,
                label_ink=label_ink, beam=beam)


# Each theme is one colour and its own tints on neutral greys. Other colours only appear where
# they mean something: red for what is wrong, and the colour that a category was given.
# `label` is the tag of a place, `beam` a line that marks or divides.
THEMES = [
    Theme("racking", "Racking blue",
          _p("#EDF1F6", "#FFFFFF", "#E1E8F0", "#132033", "#4D5C6E", "#C6D1DD", "#1A478A", "#FFFFFF",
             "#1A478A", "#FFFFFF", "#D3E2F7", "#12335F", "#8AAAD6"),
          _p("#0F1823", "#172433", "#0B131C", "#E5ECF4", "#9FB1C4", "#2D4056", "#16365F", "#FFFFFF",
             "#8FBCF6", "#0A1A2E", "#2B4A73", "#EAF2FD", "#4D74A8")),
    Theme("cabinet", "Cabinet green",
          _p("#ECF2EE", "#FFFFFF", "#DFE9E2", "#14231A", "#4A5F51", "#C2D2C7", "#1D5938", "#FFFFFF",
             "#1D5938", "#FFFFFF", "#D2E8DA", "#123D26", "#86B69A"),
          _p("#0F1A14", "#17261E", "#0B140F", "#E3EFE7", "#9DB6A6", "#2C4437", "#174A2E", "#FFFFFF",
             "#86D3A4", "#062113", "#28523B", "#E8F6EE", "#4B8363")),
    Theme("harbour", "Harbour teal",
          _p("#EAF2F3", "#FFFFFF", "#DCE8EA", "#0F2326", "#475E62", "#BED0D3", "#0B5661", "#FFFFFF",
             "#0B5661", "#FFFFFF", "#CDE7EB", "#083E46", "#7FB4BD"),
          _p("#0C191C", "#14262A", "#081315", "#E1EEF0", "#99B4B9", "#294347", "#0B454E", "#FFFFFF",
             "#7CD0DC", "#02211F", "#1F4E57", "#E3F5F8", "#46838E")),
    Theme("plum", "Plum ink",
          _p("#F3EFF4", "#FFFFFF", "#E9E1EB", "#25152A", "#635069", "#D5C8D8", "#5A2462", "#FFFFFF",
             "#5A2462", "#FFFFFF", "#EADBEE", "#431A49", "#BC98C3"),
          _p("#1A121D", "#271B2B", "#140D16", "#F0E7F2", "#BBA6C0", "#45324B", "#4A1D51", "#FFFFFF",
             "#DDA5E6", "#2A0B30", "#55305C", "#F8ECFA", "#8A5F92")),
    Theme("brick", "Brick red",
          _p("#F3EFEF", "#FFFFFF", "#E9E0E0", "#291616", "#675151", "#D7C8C8", "#7C2222", "#FFFFFF",
             "#7C2222", "#FFFFFF", "#F2DCDC", "#5C1919", "#CB9A9A"),
          _p("#1C1313", "#2A1D1D", "#160E0E", "#F3E8E8", "#C3AAAA", "#4B3535", "#661B1B", "#FFFFFF",
             "#F2A3A0", "#350A0A", "#5E3030", "#FBECEC", "#9A6464")),
    Theme("toner", "Toner grey",
          _p("#F0F1F2", "#FFFFFF", "#E3E5E7", "#1B1D20", "#565A60", "#CDD0D4", "#33373D", "#FFFFFF",
             "#33373D", "#FFFFFF", "#DADDE1", "#202327", "#A3A8AF"),
          _p("#141517", "#1F2124", "#0E0F10", "#ECEDEE", "#AEB2B8", "#3A3E43", "#2A2D31", "#FFFFFF",
             "#D3D7DC", "#17191C", "#40454B", "#F3F4F5", "#6C727A")),
    Theme("contrast", "High contrast",
          _p("#FFFFFF", "#FFFFFF", "#EDEDED", "#000000", "#2B2B2B", "#000000", "#000000", "#FFFFFF",
             "#0000B8", "#FFFFFF", "#FFEB00", "#000000", "#000000"),
          _p("#000000", "#000000", "#1C1C1C", "#FFFFFF", "#E0E0E0", "#FFFFFF", "#000000", "#FFFFFF",
             "#FFEB00", "#000000", "#FFEB00", "#000000", "#FFFFFF")),
]

# key, name shown to people, short description, CSS family for text, for headings and labels
FONTS = [
    ("barlow", "Barlow", "Road-sign lettering", "'Barlow'", "'Barlow Semi Condensed'"),
    ("plex", "IBM Plex Sans", "Crisp and technical", "'IBM Plex Sans'", None),
    ("source", "Source Sans", "Quiet and compact", "'Source Sans 3'", None),
    ("lora", "Lora", "A bookish serif", "'Lora'", None),
    ("atkinson", "Atkinson Hyperlegible", "Made for low vision", "'Atkinson Hyperlegible'", None),
    ("dyslexic", "OpenDyslexic", "Weighted letter shapes", "'OpenDyslexic'", None),
    ("system", "Device font", "Whatever this device uses", "system-ui", None),
]

MODES = [("auto", "Match device"), ("light", "Light"), ("dark", "Dark")]
TEXT_SIZES = [("small", "Small"), ("normal", "Normal"), ("large", "Large"), ("larger", "Larger")]
# How much room text takes compared with the default. Decides when the layout switches.
TEXT_SCALE = {"small": 0.9375, "normal": 1, "large": 1.125, "larger": 1.25}
FONT_WIDTH = {"dyslexic": 1.3, "atkinson": 1.05, "plex": 1.05}
DENSITIES = [("comfortable", "Comfortable"), ("compact", "Compact")]

THEME_CHOICES = [(t.key, t.name) for t in THEMES]
FONT_CHOICES = [(f[0], f[1]) for f in FONTS]


def resolve(user, site):
    """Combine a person's choices with the branch defaults."""
    own = user if (user is not None and user.is_authenticated and site.allow_personal_appearance) else None

    def pick(name):
        return (getattr(own, name, "") if own else "") or getattr(site, f"default_{name}")

    look = {name: pick(name) for name in ("theme", "mode", "font", "text_size", "density")}
    scale = TEXT_SCALE[look["text_size"]] * FONT_WIDTH.get(look["font"], 1)
    return {**look, "phone_below": round(704 * scale), "narrow_below": round(992 * scale)}
