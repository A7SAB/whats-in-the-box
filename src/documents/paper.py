"""Everything about fitting labels on A4. All sizes are in millimetres."""
from dataclasses import dataclass

A4_WIDTH, A4_HEIGHT = 210, 297
MARGIN = 8  # most office printers can't print closer to the edge
GAP = 3  # room to cut between labels
# Below this the QR code gets too small for phone cameras; above it the label leaves the paper.
MIN_WIDTH, MIN_HEIGHT = 45, 22
MAX_WIDTH, MAX_HEIGHT = A4_WIDTH - 2 * MARGIN, A4_HEIGHT - 2 * MARGIN
MIN_QR = 17
MAX_LABELS = 500

PRESETS = [
    ("Drawer", 62, 38), ("Box", 95, 55), ("Large box", 95, 90), ("Half page", 194, 139), ("Full page", 194, 281),
]
MM_PER_POINT = 25.4 / 72


@dataclass(frozen=True)
class Sheet:
    width: float
    height: float

    @property
    def columns(self):
        return int((MAX_WIDTH + GAP) // (self.width + GAP))

    @property
    def rows(self):
        return int((MAX_HEIGHT + GAP) // (self.height + GAP))

    @property
    def per_page(self):
        return self.columns * self.rows

    def position(self, index):
        """Left and top of a label on its page."""
        return (MARGIN + (index % self.columns) * (self.width + GAP),
                MARGIN + (index // self.columns) * (self.height + GAP))


@dataclass(frozen=True)
class Design:
    """How one label is divided between the code and the text."""

    padding: float
    qr: float
    stacked: bool  # code above the text, for tall labels
    text_width: float
    text_height: float

    @property
    def half_qr(self):
        return self.qr / 2


def design(width, height):
    padding = min(8, max(2, min(width, height) * 0.07))
    inner_w, inner_h = width - 2 * padding, height - 2 * padding
    stacked = height > width * 0.8
    if stacked:
        qr = max(MIN_QR, min(inner_w, inner_h * 0.55))
        return Design(padding, qr, True, inner_w, inner_h - qr - padding)
    qr = max(MIN_QR, min(inner_h, inner_w * 0.42))
    return Design(padding, qr, False, inner_w - qr - padding, inner_h)


def _lines(text, size, width):
    """How many lines a text needs. Character widths are estimated on the generous side."""
    per_line = max(1, int(width / (size * MM_PER_POINT * 0.53)))
    lines, used = 1, 0
    for word in text.split():
        length = len(word)
        if used and used + 1 + length > per_line:
            lines, used = lines + 1, 0
        if length > per_line:  # a very long word is broken
            lines += (length - 1) // per_line
            length = length % per_line or per_line
        used += length + (1 if used else 0)
    return lines


def fit(number, name, details, area, largest=72.0):
    """The largest type that fits. Returns (name size in points, number size, detail size, name, details)."""
    def needed(size, name, details):
        height = _lines(number, size * 1.7, area.text_width) * size * 1.7 * 1.05 if number else 0
        height += _lines(name, size, area.text_width) * size * 1.15
        small = max(5.5, size * 0.62)
        height += sum(_lines(d, small, area.text_width) * small * 1.25 for d in details)
        return height * MM_PER_POINT

    details = list(details)
    longest = max((len(w) for w in name.split()), default=1)
    size = largest
    while size > 7:
        # Short names look wrong when broken: “Drawer 2” belongs on one line.
        if len(name) <= 14 and _lines(name, size, area.text_width) > 1:
            size -= 0.5
            continue
        word_fits = longest > 22 or longest * size * MM_PER_POINT * 0.53 <= area.text_width
        if word_fits and needed(size, name, details) <= area.text_height:
            break
        size -= 0.5
    while details and needed(size, name, details) > area.text_height:
        details.pop()  # the least important ones are last
    while len(name) > 8 and needed(size, name, details) > area.text_height:
        name = name[:-2].rstrip("… ") + "…"
    return size, size * 1.7, max(5.5, size * 0.62), name, details
