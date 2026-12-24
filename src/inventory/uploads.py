"""Checking uploaded files by their content, never by their name."""
import io
import warnings

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_PIXELS = 40_000_000
MAX_SIDE = 2000


def clean_upload(upload):
    """Return (content, content type). Images are re-encoded, which drops any
    hidden payload and metadata such as GPS position."""
    if upload.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise ValidationError(f"This file is too large. The limit is {settings.MAX_UPLOAD_MB} MB.")
    data = upload.read()
    if data.startswith(b"%PDF-"):
        return ContentFile(data), "application/pdf"
    image = _reencode(data)
    if image:
        return image
    raise ValidationError("Use a JPEG, PNG or WebP image, or a PDF.")


def _reencode(data):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            image = Image.open(io.BytesIO(data), formats=["JPEG", "PNG", "WEBP"])
            if image.width * image.height > MAX_PIXELS:
                raise ValidationError("This image has too many pixels. Resize it and try again.")
            image = ImageOps.exif_transpose(image)
            image.load()
    except ValidationError:
        raise
    except Exception:  # Pillow raises many different errors for broken files
        return None
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    out = io.BytesIO()
    if "A" in image.getbands() or "transparency" in image.info:
        image.convert("RGBA").save(out, "PNG")
        return ContentFile(out.getvalue()), "image/png"
    image.convert("RGB").save(out, "JPEG", quality=85)
    return ContentFile(out.getvalue()), "image/jpeg"
