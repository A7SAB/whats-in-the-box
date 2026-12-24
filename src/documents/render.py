"""Turning templates into A4 PDFs, and PDF pages into pictures for the preview."""
import base64
import io
from pathlib import Path

import pypdfium2
import segno
from django.conf import settings
from django.template.loader import render_to_string
from weasyprint import HTML
from weasyprint.urls import URLFetcher

from core.models import SiteSettings

FONTS = Path(settings.BASE_DIR) / "static" / "fonts"
FACES = [("Label", "barlow-semi-condensed", 700), ("Text", "barlow", 400), ("Text", "barlow", 600)]


class FontsOnly(URLFetcher):
    """Documents may load the bundled fonts and nothing else: no network, no other files."""

    def fetch(self, url, headers=None):
        if url.startswith("data:image/") or url.startswith(FONTS.as_uri() + "/"):
            return super().fetch(url, headers)
        raise ValueError("Blocked address in a document")


def _font_css():
    css = []
    for family, slug, weight in FACES:
        for script in ("latin", "latin-ext"):
            css.append((family, weight, FONTS / f"{slug}-{script}-{weight}-normal.woff2", script))
    # Weights are matched so that Arabic is bold where the Latin text is.
    css += [(f"{family} Arabic", weight, FONTS / f"ibm-plex-sans-arabic-arabic-{weight}-normal.woff2", "")
            for family, weight in (("Label", 700), ("Text", 400), ("Text", 600))]
    return "".join(
        f'@font-face{{font-family:"{family}{" Ext" if script == "latin-ext" else ""}";font-weight:{weight};'
        f'src:url("{path.as_uri()}")}}' for family, weight, path, script in css)


def make_pdf(template, context):
    html = render_to_string(template, {**context, "font_css": _font_css()})
    return HTML(string=html, url_fetcher=FontsOnly()).write_pdf()


def page_count(pdf):
    document = pypdfium2.PdfDocument(pdf)
    try:
        return len(document)
    finally:
        document.close()


def page_picture(pdf, number, width=1000):
    """One page as PNG, exactly as it will print. `number` starts at 1."""
    document = pypdfium2.PdfDocument(pdf)
    try:
        page = document[number - 1]
        image = page.render(scale=width / page.get_width()).to_pil()
        out = io.BytesIO()
        image.convert("RGB").quantize(128).save(out, "PNG")
        return out.getvalue()
    finally:
        document.close()


def qr_picture(address):
    out = io.BytesIO()
    segno.make(address, error="m", micro=False).save(out, kind="svg", border=4, dark="#000", light="#fff", scale=1,
                                                     omitsize=True)
    return "data:image/svg+xml;base64," + base64.b64encode(out.getvalue()).decode()


def photo_picture(attachment, side=500):
    from PIL import Image

    try:
        with attachment.file.open("rb") as stream:
            image = Image.open(stream)
            image.thumbnail((side, side))
            out = io.BytesIO()
            image.convert("RGB").save(out, "JPEG", quality=80)
    except OSError:
        return ""
    return "data:image/jpeg;base64," + base64.b64encode(out.getvalue()).decode()


def logo_picture():
    site = SiteSettings.load()
    if site.logo:
        try:
            with site.logo.open("rb") as stream:
                return "data:image/png;base64," + base64.b64encode(stream.read()).decode()
        except FileNotFoundError:
            pass
    mark = Path(settings.BASE_DIR) / "static" / "logo.svg"
    return "data:image/svg+xml;base64," + base64.b64encode(mark.read_bytes()).decode()
