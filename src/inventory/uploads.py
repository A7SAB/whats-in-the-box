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


def clean_picture(upload, side=320):
    """A square picture for a category, cropped from the middle."""
    if upload.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise ValidationError(f"This picture is too large. The limit is {settings.MAX_UPLOAD_MB} MB.")
    found = _reencode(upload.read())
    if not found:
        raise ValidationError("Use a JPEG, PNG or WebP image.")
    content, content_type = found
    image = ImageOps.fit(Image.open(content), (side, side))
    out = io.BytesIO()
    image.save(out, "PNG" if content_type == "image/png" else "JPEG", **({} if content_type == "image/png" else
                                                                         {"quality": 88}))
    return ContentFile(out.getvalue())


def clean_category_logo(data, side=320):
    """A logo from a pack: whole, on a transparent square."""
    found = _reencode(data)
    if not found:
        raise ValidationError("Use a JPEG, PNG or WebP image. SVG isn't accepted, because it can contain scripts.")
    image = Image.open(found[0]).convert("RGBA")
    out = io.BytesIO()
    ImageOps.pad(image, (side, side), color=(0, 0, 0, 0)).save(out, "PNG")
    return ContentFile(out.getvalue())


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


def clean_logo(upload):
    """A logo keeps its shape and transparency, and always becomes a PNG."""
    if upload.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise ValidationError(f"This picture is too large. The limit is {settings.MAX_UPLOAD_MB} MB.")
    found = _reencode(upload.read())
    if not found:
        raise ValidationError("Use a JPEG, PNG or WebP image for the logo.")
    image = Image.open(found[0])
    image.thumbnail((640, 200))
    out = io.BytesIO()
    image.save(out, "PNG")
    return ContentFile(out.getvalue())
