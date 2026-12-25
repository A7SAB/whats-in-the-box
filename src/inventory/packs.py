"""Packs: logos for categories, and ready-made lists of categories, groups, templates, models and places.

A pack is a JSON file, or a zip with that file as pack.json and its pictures. wiki/reference/pack-format.md
describes the format. Reading one checks all of it, so what is stored is always usable.
Adding a pack stores it; nothing in the inventory changes until somebody picks what to
take over from it, and that only adds what isn't there yet. Packs hold data, never code.

The models in a pack are models without a record: suggestions, that the catalogue leaves out until there
is one. A template can't have versions, and one for each suggestion would fill the list of templates.
"""
import io
import json
import re
import unicodedata
import zipfile
import zlib
from functools import cache
from pathlib import Path, PurePosixPath

from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import Q
from django.utils.text import slugify

from audit.log import record

from . import services, setups
from .icons import CATEGORY_ICONS
from .models import (
    COLOURS,
    Attribute,
    Category,
    CategoryField,
    Group,
    Location,
    Logo,
    Need,
    Pack,
    Product,
    ProductAttribute,
    Template,
    Variant,
)
from .uploads import clean_category_logo

FORMAT, FORMAT_VERSION = "whats-in-the-box-pack", 2  # version 1 had no templates, attributes, settings and versions
BUILT_IN = Path(__file__).parent / "ready_packs"
MAX_BYTES = 20 * 1024 * 1024  # of the whole file
MAX_JSON = 2 * 1024 * 1024
MAX_PICTURE = 5 * 1024 * 1024
MAX_PROBLEMS = 30
MAX_ALL_VERSIONS = 5000  # of all models together
PICTURES = {".png", ".jpg", ".jpeg", ".webp"}
SLUG = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*\Z")
NEEDS = {"ask": Need.OPTIONAL, "must": Need.REQUIRED, "hide": Need.HIDDEN}
ASKED = {"description": "need_description", "brand": "need_manufacturer", "model_number": "need_model_number",
         "part_number": "need_part_number", "serial_number": "serial_numbers"}
MODEL_FIELDS = {"brand": "manufacturer", "model_number": "model_number", "part_number": "part_number", "unit": "unit",
                "description": "description"}
PARTS = ("attributes", "categories", "groups", "templates", "models", "locations")
SETTINGS = ["tracking", "comes_back", "alert", "conditions", "attributes", "batches", "expiry_days", "check_days"]


class PackError(ValidationError):
    """What is wrong with a pack, one line for each problem, with the place in the file."""


# --- Reading ----------------------------------------------------------------

class Checker:
    """Walks through the JSON, returns clean values and collects every problem it meets."""

    def __init__(self):
        self.problems = []

    def wrong(self, where, text):
        if len(self.problems) < MAX_PROBLEMS:
            self.problems.append(f"{where}: {text}")

    def text(self, row, key, where, longest, needed=False, lines=False):
        value = row.get(key, "")
        where = f"{where}.{key}" if where else key
        if not isinstance(value, str):
            self.wrong(where, "must be text in quotes.")
            return ""
        value = unicodedata.normalize("NFC", value).replace("\r\n", "\n").replace("\t", " ").strip()
        if any(unicodedata.category(c) in ("Cc", "Cs") and not (lines and c == "\n") for c in value):
            self.wrong(where, "has a line break or another invisible character in it.")
        elif len(value) > longest:
            self.wrong(where, f"is {len(value)} characters long. The most is {longest}.")
        elif needed and not value:
            self.wrong(where, "must be filled in.")
        return value

    def choice(self, row, key, where, choices, default):
        value = row.get(key, default)
        if not isinstance(value, str) or value not in choices:
            self.wrong(f"{where}.{key}", f"“{str(value)[:40]}” isn't one of: {', '.join(choices)}.")
            return default
        return value

    def flag(self, row, key, where, default=False):
        value = row.get(key, default)
        if value is not default and not isinstance(value, bool):
            self.wrong(f"{where}.{key}", "must be true or false.")
            return default
        return value

    def number(self, row, key, where, most):
        value = row.get(key)
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= most):
            self.wrong(f"{where}.{key}", "must be a whole number." if not isinstance(value, int) or isinstance(value, bool)
                       else f"must be a whole number from 0 to {most}.")
            return None
        return value

    def rows(self, data, key, where, most, keys):
        """The objects in a list, each with its place in the file."""
        found, place = data.get(key, []), f"{where}.{key}" if where else key
        if not isinstance(found, list):
            self.wrong(place, "must be a list, in [ ].")
            return []
        if len(found) > most:
            self.wrong(place, f"has {len(found)} entries. The most is {most}.")
            return []
        rows = []
        for number, row in enumerate(found, 1):
            if self.is_object(row, f"{place} {number}", keys):
                rows.append((row, f"{place} {number}"))
        return rows

    def is_object(self, row, where, keys):
        if not isinstance(row, dict):
            self.wrong(where, "must be an object, in { }.")
            return False
        for key in row:
            if key not in keys:
                self.wrong(where, f"“{str(key)[:40]}” isn't known here. Use: {', '.join(keys)}.")
        return True

    def once(self, seen, key, where, what):
        key = tuple(part.casefold() for part in key)
        if key in seen:
            self.wrong(where, f"{what} is in the list twice.")
        seen.add(key)


def _length(model, field):
    return model._meta.get_field(field).max_length


def check(data):
    """The clean content of a pack. Raises PackError with everything that is wrong."""
    to = Checker()
    if not isinstance(data, dict) or data.get("format") != FORMAT:
        raise PackError(f"This is not a pack: it must be an object with \"format\": \"{FORMAT}\".")
    version = data.get("format_version")
    if isinstance(version, bool) or version not in (1, FORMAT_VERSION):
        raise PackError(f"This pack has format_version {str(version)[:20]}. "
                        f"This version of the application reads 1 and {FORMAT_VERSION}.")
    newer = version > 1
    to.is_object(data, "pack", ["format", "format_version", "id", "name", "version", "description", "author", "logos",
                                *(part for part in PARTS if newer or part not in ("attributes", "templates"))])
    pack = {"id": to.text(data, "id", "", 60, needed=True), "name": to.text(data, "name", "", 80, needed=True),
            "version": to.text(data, "version", "", 20), "author": to.text(data, "author", "", 80),
            "description": to.text(data, "description", "", 400, lines=True)}
    if pack["id"] and not SLUG.match(pack["id"]):
        to.wrong("id", "can only have small letters, digits and single dashes, such as university-lab.")
    pack["logos"] = _logos(to, data)
    library = _Library(to, data if newer else {})
    pack["attributes"] = library.rows
    pack["categories"] = _categories(to, data, {row["id"] for row in pack["logos"]}, newer)
    pack["groups"] = _groups(to, data)
    pack["templates"] = _templates(to, data, library) if newer else []
    pack["models"] = _models(to, data, library, newer)
    pack["locations"] = _locations(to, data)
    library.check_used()
    if not to.problems and not any(pack[part] for part in ("logos", *PARTS)):
        to.wrong("pack", "there is nothing in it.")
    if to.problems:
        raise PackError(to.problems)
    return pack


def _logos(to, data):
    found, seen = [], set()
    for row, where in to.rows(data, "logos", "", 300, ["id", "name", "picture"]):
        logo = {"id": to.text(row, "id", where, 60, needed=True), "name": to.text(row, "name", where, 80, needed=True),
                "picture": to.text(row, "picture", where, 200, needed=True)}
        if logo["id"] and not SLUG.match(logo["id"]):
            to.wrong(f"{where}.id", "can only have small letters, digits and single dashes.")
        if PurePosixPath(logo["picture"]).suffix.lower() not in PICTURES:
            to.wrong(f"{where}.picture", "must be a PNG, JPEG or WebP file in the zip.")
        to.once(seen, (logo["id"],), where, f"“{logo['id']}”")
        found.append(logo)
    return found


def _categories(to, data, logos, newer):
    found, seen = [], set()
    keys = ["name", "icon", "logo", "colour", "tracking", "fields", "details"]
    for row, where in to.rows(data, "categories", "", 300, keys):
        category = {
            "name": to.text(row, "name", where, _length(Category, "name"), needed=True),
            "icon": row.get("icon", "package"), "logo": to.text(row, "logo", where, 60),
            "colour": to.choice(row, "colour", where, [key for key, _ in COLOURS], "slate"),
            "tracking": to.choice(row, "tracking", where, Category.Tracking.values, "counted"), "fields": {},
            "details": []}
        if category["icon"] not in CATEGORY_ICONS:
            to.wrong(f"{where}.icon", f"“{str(category['icon'])[:40]}” isn't an icon this application has.")
        if category["logo"] and category["logo"] not in logos:
            to.wrong(f"{where}.logo", f"“{category['logo'][:40]}” isn't the id of one of the logos in this pack.")
        asked = row.get("fields", {})
        if to.is_object(asked, f"{where}.fields", list(ASKED)):
            category["fields"] = {key: to.choice(asked, key, f"{where}.fields", list(NEEDS), "ask")
                                  for key in asked if key in ASKED}
        if category["tracking"] == "counted" and category["fields"].get("serial_number", "hide") != "hide":
            to.wrong(f"{where}.fields.serial_number", "needs “tracking”: “pieces”. Counted things have no serial numbers.")
        labels = set()
        for own, place in to.rows(row, "details", where, 40, ["label", "kind", "required", *(["warn_days"] if newer else [])]):
            detail = {"label": to.text(own, "label", place, _length(CategoryField, "label"), needed=True),
                      "kind": to.choice(own, "kind", place, CategoryField.Kind.values, "text"),
                      "required": to.flag(own, "required", place),
                      "warn_days": to.number(own, "warn_days", place, 3650) if newer else None}
            if detail["warn_days"] is not None and detail["kind"] != "date":
                to.wrong(f"{place}.warn_days", "is only for a date.")
            to.once(labels, (detail["label"],), place, f"“{detail['label']}”")
            category["details"].append(detail)
        to.once(seen, (category["name"],), where, f"“{category['name']}”")
        found.append(category)
    return found


def _groups(to, data):
    found, seen = [], set()
    for row, where in to.rows(data, "groups", "", 300, ["name", "description"]):
        found.append({"name": to.text(row, "name", where, _length(Group, "name"), needed=True),
                      "description": to.text(row, "description", where, _length(Group, "description"))})
        to.once(seen, (found[-1]["name"],), where, f"“{found[-1]['name']}”")
    return found


class _Library:
    """The attributes of a pack. Its templates and models name them, and only need to say here what kind they are."""

    def __init__(self, to, data):
        self.to, self.rows, self.kinds, self.used = to, [], {}, set()
        seen = set()
        for row, where in to.rows(data, "attributes", "", 300, ["label", "kind", "choices"]):
            label = to.text(row, "label", where, _length(Attribute, "label"), needed=True)
            kind = to.choice(row, "kind", where, Attribute.Kind.values, "text")
            to.once(seen, (label,), where, f"“{label}”")
            self.kinds[label.casefold()] = kind
            self.rows.append({"label": label, "kind": kind, "choices": self.choices(row, where, kind)})

    def choices(self, row, where, kind):
        given = row.get("choices", [])
        if not isinstance(given, list):
            self.to.wrong(f"{where}.choices", "must be a list, in [ ].")
            return []
        if given and kind not in ("choice", "colour"):
            self.to.wrong(f"{where}.choices", "is only for the kinds choice and colour.")
        if len(given) > setups.MAX_CHOICES:
            self.to.wrong(f"{where}.choices", f"has {len(given)} entries. The most is {setups.MAX_CHOICES}.")
            return []
        found, seen = [], set()
        for number, own in enumerate(given, 1):
            place, own = f"{where}.choices {number}", {"name": own} if isinstance(own, str) else own
            if not self.to.is_object(own, place, ["name", "colour"]):
                continue
            name = self.to.text(own, "name", place, 60, needed=True)
            colour = self.to.choice(own, "colour", place, [key for key, _ in COLOURS], "") if "colour" in own else ""
            self.to.once(seen, (name,), place, f"“{name}”")
            found.append({"name": name, "colour": colour})
        return found

    def attributes(self, given, where):
        """The ones that a template or model uses, each with its kind."""
        found = []
        for row, place in self.to.rows(given, "attributes", where, setups.MAX_ATTRIBUTES, [
                "label", "kind", "level", "required", "warn_days", "choices"]):
            label = self.to.text(row, "label", place, _length(Attribute, "label"), needed=True)
            key = label.casefold()
            kind = self.to.choice(row, "kind", place, Attribute.Kind.values, "text") if "kind" in row \
                else self.kinds.get(key, "text")
            if self.kinds.setdefault(key, kind) != kind:
                self.to.wrong(f"{place}.kind", f"“{label}” is of the kind {self.kinds[key]} elsewhere in this pack.")
            warn = self.to.number(row, "warn_days", place, 3650)
            if warn is not None and kind != "date":
                self.to.wrong(f"{place}.warn_days", "is only for a date.")
            self.used.add(key)
            found.append({"label": label, "kind": kind, "warn_days": warn, "choices": self.choices(row, place, kind),
                          "level": self.to.choice(row, "level", place, ProductAttribute.Level.values, "item"),
                          "required": self.to.flag(row, "required", place, row.get("level") == "version")})
        return found

    def check_used(self):
        for row in self.rows:
            if row["label"] and row["label"].casefold() not in self.used:
                self.to.wrong("attributes", f"“{row['label']}” isn't used by any template or model in this pack.")


def _settings(to, row, where, library, template=False):
    """The settings of a template or model, as setups.clean_setup gives them. Empty when there are none."""
    given, where = row.get("settings", {}), f"{where}.settings"
    if not to.is_object(given, where, [*SETTINGS, "locks"] if template else SETTINGS) or not given:
        return {}
    before, raw = len(to.problems), {}
    if "tracking" in given:
        raw["tracking"] = to.choice(given, "tracking", where, Product.Follow.values, "")
    raw["comes_back"] = to.flag(given, "comes_back", where, None)
    raw["batches"] = to.flag(given, "batches", where)
    for key in ("expiry_days", "check_days"):
        raw[key] = to.number(given, key, where, 3650)
    if raw["expiry_days"] is not None and not raw["batches"]:
        to.wrong(f"{where}.expiry_days", "needs “batches”: true.")
    alert = given.get("alert", {})
    if to.is_object(alert, f"{where}.alert", ["on", "scope"]):
        # A place isn't in the pack, so only a template can say that somebody has to choose one.
        scopes = [scope for scope in Product.Scope.values if template or scope != "place"]
        raw["alert"] = {"on": to.flag(alert, "on", f"{where}.alert", True),
                        "scope": to.choice(alert, "scope", f"{where}.alert", scopes, "total")}
    raw["conditions"] = [{
        "name": to.text(own, "name", place, 40, needed=True),
        "meaning": to.choice(own, "meaning", place, list(setups.MEANINGS), "fine"),
        "counts": to.flag(own, "counts", place, True), "stops": to.flag(own, "stops", place)}
        for own, place in to.rows(given, "conditions", where, setups.MAX_CONDITIONS, ["name", "meaning", "counts", "stops"])]
    raw["attributes"] = library.attributes(given, where)
    locks = given.get("locks", [])
    if not isinstance(locks, list) or any(lock not in list(setups.PARTS) for lock in locks):
        to.wrong(f"{where}.locks", f"must be a list with any of: {', '.join(setups.PARTS)}.")
    raw["locks"] = locks
    if len(to.problems) > before:
        return {}
    try:
        settings = setups.clean_setup(raw)
        return settings if settings != setups.clean_setup({}) else {}
    except ValidationError as exc:
        for part, messages in (exc.message_dict if hasattr(exc, "error_dict") else {"": exc.messages}).items():
            for message in messages:
                to.wrong(f"{where}.{part}".rstrip("."), message)
        return {}


def _low(to, row, where, settings):
    low = to.number(row, "low_stock_at", where, 1_000_000)
    if low is not None and settings.get("tracking") == Product.Follow.LABEL:
        to.wrong(f"{where}.low_stock_at", "doesn't go with “tracking”: “label”. The label says when it runs low.")
    return low


def _shared(to, row, where):
    return {key: to.text(row, key, where, _length(Product, field), lines=key == "description")
            for key, field in MODEL_FIELDS.items()}


def _templates(to, data, library):
    found, seen = [], set()
    for row, where in to.rows(data, "templates", "", 300, ["name", "category", "details", "low_stock_at", "settings"]):
        template = {"name": to.text(row, "name", where, _length(Template, "name"), needed=True),
                    "category": to.text(row, "category", where, _length(Category, "name")), "details": {}}
        details = row.get("details", {})
        if to.is_object(details, f"{where}.details", ["name", *MODEL_FIELDS]):
            place = f"{where}.details"
            template["details"] = {key: value for key, value in {
                "name": to.text(details, "name", place, _length(Product, "name")), **_shared(to, details, place)}.items()
                if value}
        template["settings"] = _settings(to, row, where, library, template=True)
        template["low_stock_at"] = _low(to, row, where, template["settings"])
        to.once(seen, (template["category"], template["name"]), where, f"“{template['name']}”")
        found.append(template)
    return found


def _models(to, data, library, newer):
    found, seen, versions = [], set(), 0
    keys = ["name", "category", *MODEL_FIELDS, "low_stock_at", *(["settings", "values", "versions"] if newer else [])]
    for row, where in to.rows(data, "models", "", 2000, keys):
        model = {"name": to.text(row, "name", where, _length(Product, "name"), needed=True),
                 "category": to.text(row, "category", where, _length(Category, "name"), needed=True),
                 **_shared(to, row, where)}
        model["unit"] = model["unit"] or "pcs"
        if len(model["name"]) == 1:
            to.wrong(f"{where}.name", "must have at least 2 characters.")
        before = len(to.problems)
        model["settings"] = _settings(to, row, where, library) if newer else {}
        model["low_stock_at"] = _low(to, row, where, model["settings"])
        model["values"], model["versions"] = {}, []
        if newer and len(to.problems) == before:  # otherwise each value would be a problem of its own
            attributes = model["settings"].get("attributes", [])
            model["values"] = _values(to, row.get("values", {}), f"{where}.values",
                                      [own for own in attributes if own["level"] == "item"])
            model["versions"] = _versions(to, row, where, [own for own in attributes if own["level"] == "version"])
            versions += len(model["versions"])
        to.once(seen, [model[key] for key in ("category", "name", "brand", "model_number", "part_number", "unit")], where,
                f"“{model['name']}”")
        found.append(model)
    if versions > MAX_ALL_VERSIONS:
        to.wrong("models", f"have {versions} versions together. The most is {MAX_ALL_VERSIONS}.")
    return found


def _values(to, given, where, attributes):
    """{label: value} for these attributes, with the labels written as in the settings."""
    if not to.is_object(given, where, [own["label"] for own in attributes]):
        return {}
    found = {}
    for own in attributes:
        value = to.text(given, own["label"], where, 200)
        try:
            value = setups.clean_value(Attribute(label=own["label"], kind=own["kind"], choices=own["choices"]), value)
        except ValidationError as exc:
            to.wrong(where, exc.messages[0])
        if value:
            found[own["label"]] = value
        elif own["required"]:
            to.wrong(where, f"“{own['label']}” must be filled in.")
    return found


def _versions(to, row, where, attributes):
    given, found, seen = row.get("versions", []), [], set()
    if not isinstance(given, list):
        to.wrong(f"{where}.versions", "must be a list, in [ ].")
        return []
    if given and not attributes:
        to.wrong(f"{where}.versions", "needs an attribute in the settings with “level”: “version”.")
        return []
    if len(given) > setups.MAX_VERSIONS:
        to.wrong(f"{where}.versions", f"has {len(given)} entries. The most is {setups.MAX_VERSIONS}.")
        return []
    for number, own in enumerate(given, 1):
        place = f"{where}.versions {number}"
        if isinstance(own, str) and len(attributes) == 1:  # the short way
            own = {"values": {attributes[0]["label"]: own}}
        if not to.is_object(own, place, ["values", "low_stock_at", "alert_on"]):
            continue
        version = {"values": _values(to, own.get("values", {}), f"{place}.values", attributes),
                   "low_stock_at": to.number(own, "low_stock_at", place, 1_000_000),
                   "alert_on": to.flag(own, "alert_on", place, None)}
        name = _version_name(version, attributes)
        if not version["values"] and not any(own["required"] for own in attributes):
            to.wrong(place, "has nothing filled in.")
        if len(name) > _length(Variant, "name"):
            to.wrong(place, "has a name that is too long.")
        to.once(seen, (name,), place, f"“{name[:80]}”")
        found.append(version)
    return found


def _version_name(version, attributes):
    """What setups.version_for calls it."""
    return ", ".join(Attribute(kind=own["kind"]).show(version["values"].get(own["label"], "")) for own in attributes
                     if own["level"] == "version" and version["values"].get(own["label"]))


def _locations(to, data):
    found, seen = [], set()
    for row, where in to.rows(data, "locations", "", 1000, ["room", "cabinet", "spot", "kind"]):
        room, cabinet, spot = Location.tidy(*(to.text(row, key, where, _length(Location, key), needed=key == "room")
                                              for key in ("room", "cabinet", "spot")))
        kind = to.choice(row, "kind", where, Location.Kind.values, "place")
        if kind != "place" and not spot:
            to.wrong(where, f"a {kind} needs a name, in “spot”.")
        found.append({"room": room, "cabinet": cabinet, "spot": spot, "kind": kind})
        to.once(seen, (room, cabinet, spot), where, f"“{', '.join(p for p in (room, cabinet, spot) if p)}”")
    return found


def _only_once(pairs):
    found = dict(pairs)
    if len(found) != len(pairs):
        names = [key for key, _ in pairs]
        raise PackError(f"“{next(n for n in names if names.count(n) > 1)[:40]}” is there twice in one object.")
    return found


def read_json(text):
    """Text to clean content. The place of a typing mistake is part of the message."""
    if len(text) > MAX_JSON:
        raise PackError("This pack is too large.")
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise PackError("This is not a text file in UTF-8.") from exc
    try:
        return check(json.loads(text, object_pairs_hook=_only_once))
    except json.JSONDecodeError as exc:
        raise PackError(f"This is not valid JSON. Line {exc.lineno}, character {exc.colno}: {exc.msg}.") from exc
    except (ValueError, RecursionError) as exc:
        raise PackError("This is not valid JSON.") from exc


def read_file(upload):
    """(content, {logo id: cleaned picture}) from an uploaded .json or .zip."""
    if upload.size > MAX_BYTES:
        raise PackError(f"This file is too large. The limit is {MAX_BYTES // 1024 // 1024} MB.")
    data = upload.read()
    if not data.startswith(b"PK"):
        content = read_json(data)
        if content["logos"]:
            raise PackError("The logos in this pack need their pictures. Put pack.json and the pictures in one zip file.")
        return content, {}
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            return _read_zip(archive)
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError, EOFError, OSError, ValueError) as exc:
        raise PackError("This zip file is damaged, or protected with a password.") from exc


def _read_zip(archive):
    """Only files that pack.json mentions are read, each up to a limit. Nothing is unpacked to disk."""
    names = [name for name in archive.namelist() if not name.startswith("__MACOSX/")]
    # Zipping a folder instead of its contents puts everything one level down.
    found = min((n for n in names if n.rsplit("/", 1)[-1] == "pack.json"), key=lambda n: n.count("/"), default=None)
    if found is None:
        raise PackError("There is no pack.json in this zip file.")
    folder = found[:-len("pack.json")]
    content = read_json(_read_member(archive, found, MAX_JSON))
    pictures, problems = {}, []
    for logo in content["logos"]:
        name = folder + logo["picture"].removeprefix("./")
        try:
            if name not in names:
                raise ValidationError("isn't in the zip file.")
            pictures[logo["id"]] = clean_category_logo(_read_member(archive, name, MAX_PICTURE))
            logo["picture"] = f"pictures/{logo['id']}.png"  # what it is from now on
        except ValidationError as exc:
            problems.append(f"{logo['picture']}: {exc.messages[0]}")
    if problems:
        raise PackError(problems[:MAX_PROBLEMS])
    return content, pictures


def _read_member(archive, name, most):
    with archive.open(name) as stream:
        data = stream.read(most + 1)  # what it really is, whatever the zip says about its size
    if len(data) > most:
        raise PackError(f"{name}: is too large. The limit is {most // 1024 // 1024} MB.")
    return data


# --- Keeping ----------------------------------------------------------------

@cache
def built_in():
    """{id: content} of the packs that come with the application."""
    packs = [read_json(path.read_bytes()) for path in sorted(BUILT_IN.glob("*.json"))]
    return {pack["id"]: pack for pack in sorted(packs, key=lambda pack: pack["name"])}


def find(slug):
    """(content, Pack or None for a built-in one), or None."""
    if slug in built_in():
        return built_in()[slug], None
    pack = Pack.objects.filter(slug=slug).prefetch_related("logos").first()
    return (complete(pack.content), pack) if pack else None


def complete(content):
    """A pack that was stored before 1.7 lacks what is new since then."""
    if "templates" in content:
        return content
    return {**content, "attributes": [], "templates": [],
            "categories": [{**row, "details": [{**own, "warn_days": None} for own in row["details"]]}
                           for row in content["categories"]],
            "models": [{**row, "settings": {}, "values": {}, "versions": []} for row in content["models"]]}


@transaction.atomic
def store(actor, content, pictures):
    """Keep a pack, or replace the one with the same id. Categories follow its logos to the new version."""
    actor.require("catalogue.manage")
    if content["id"] in built_in():
        raise PackError(f"id: “{content['id']}” belongs to a pack that comes with the application. Choose another id.")
    pack = Pack.objects.select_for_update().filter(slug=content["id"]).first()
    created = pack is None
    pack = pack or Pack(slug=content["id"], added_by=actor.user)
    pack.name, pack.content = content["name"], content
    pack.full_clean(exclude=["content"])
    pack.save()
    for row in content["logos"]:
        _store_logo(pack, row["id"], row["name"], pictures[row["id"]])
    # A logo that is gone from the new version stays for as long as a category uses it.
    for logo in pack.logos.filter(categories=None).exclude(key__in=[row["id"] for row in content["logos"]]):
        _delete_logo(logo)
    record(actor, "pack.added" if created else "pack.updated", pack, note=f"version {content['version']}"
           if content["version"] else "")
    return pack


def _store_logo(pack, key, name, picture):
    old = pack.logos.filter(key=key).first()
    if old and old.name == name and _bytes(old) == picture.read():
        return
    picture.seek(0)
    if old:
        old.key = f"old-{old.pk}"
        old.save(update_fields=["key"])
    new = Logo(pack=pack, key=key, name=name)
    new.image.save("logo", ContentFile(picture.read()), save=False)
    new.full_clean()
    new.save()
    if old:
        old.categories.update(logo=new)
        _delete_logo(old)


def _bytes(logo):
    try:
        with logo.image.open("rb") as stream:
            return stream.read()
    except FileNotFoundError:
        return b""


def _delete_logo(logo):
    services.delete_files_after_commit([(logo.image.storage, logo.image.name)])
    logo.delete()


def store_pictures(actor, name, uploads):
    """A logo pack from loose pictures. Using the name of an earlier one adds to that."""
    actor.require("catalogue.manage")
    slug = _slug(name, "logos")
    content, pictures = _to_add_to(slug, name)
    rows = {row["id"]: row for row in content["logos"] if row["id"] in pictures}
    problems = []
    for upload in uploads:
        title = " ".join(re.sub(r"[_\-]+", " ", PurePosixPath(upload.name).stem).split())[:80] or "Logo"
        key = _slug(title, "logo")
        try:
            if upload.size > MAX_PICTURE:
                raise ValidationError(f"is too large. The limit is {MAX_PICTURE // 1024 // 1024} MB.")
            pictures[key] = clean_category_logo(upload.read())
        except ValidationError as exc:
            problems.append(f"{upload.name}: {exc.messages[0]}")
        rows[key] = {"id": key, "name": title[:1].upper() + title[1:], "picture": f"pictures/{key}.png"}
    if problems:
        raise PackError(problems[:MAX_PROBLEMS])
    return store(actor, check({**_as_file(content), "logos": list(rows.values())}), pictures)


def _to_add_to(slug, name):
    """(content, pictures) of the pack with this id, or of a new one."""
    existing = Pack.objects.filter(slug=slug).first()
    if not existing:
        return check_empty(slug, name), {}
    return complete(existing.content), {logo.key: ContentFile(_bytes(logo)) for logo in existing.logos.all()}


@transaction.atomic
def store_products(actor, name, products, *, category, brand="", template=None):
    """A pack from a typed list, such as everything that somebody buys from one maker. The name of an earlier one adds to that.

    `products` are (name, model number) pairs. Each works as the template says, if there is one.
    """
    actor.require("catalogue.manage")
    slug = _slug(name, "list")
    if slug in built_in():
        raise ValidationError({"name": "A pack that comes with the application has this name. Choose another one."})
    content, pictures = _to_add_to(slug, name)
    here = Category.objects.filter(name__iexact=category).prefetch_related("fields").first()
    category = here.name if here else category
    if category.casefold() not in {row["name"].casefold() for row in content["categories"]}:
        content["categories"].append(_share_category(here) if here else {
            "name": category, "icon": "package", "logo": "", "colour": "slate", "tracking": "counted", "fields": {},
            "details": []})
    library = {row["label"].casefold(): row for row in content["attributes"]}
    details, settings = (template.details if template else {}), {"settings": {}, "low_stock_at": None}
    if template:
        setup = {**setups.clean_setup(template.setup), "locks": []}
        if setup["alert"]["scope"] == Product.Scope.PLACE:
            setup["alert"]["scope"] = Product.Scope.TOTAL.value  # which place isn't in a pack
        for own in setup["attributes"]:  # nothing is filled in yet
            own["required"] = own["required"] and own["level"] != "item"
        settings = _share_settings(setups.clean_setup(setup), library)
    content["attributes"] = list(library.values())
    keys = ("category", "name", "brand", "model_number", "part_number", "unit")
    seen = {tuple(row[key].casefold() for key in keys) for row in content["models"]}
    for product, number in products:
        row = {"name": product, "category": category, **settings, "values": {}, "versions": [],
               **{key: details.get(field, "") for key, field in MODEL_FIELDS.items()}}
        row.update(brand=brand or row["brand"], model_number=number or row["model_number"], unit=row["unit"] or "pcs")
        identity = tuple(row[key].casefold() for key in keys)
        if identity not in seen:
            seen.add(identity)
            content["models"].append(row)
    return store(actor, check(_as_file(content)), pictures)


def _slug(name, prefix):
    """Names in other scripts have no letters that fit, so they get a number that is always the same."""
    return slugify(name)[:60].strip("-") or f"{prefix}-{zlib.crc32(name.casefold().encode())}"


def check_empty(slug, name):
    return {"id": slug, "name": name.strip(), "version": "", "author": "", "description": "", "logos": [],
            **{part: [] for part in PARTS}}


@transaction.atomic
def remove(actor, pack):
    """What was taken over from it stays. Categories with one of its logos go back to their icon."""
    actor.require("catalogue.manage")
    services.delete_files_after_commit([(logo.image.storage, logo.image.name) for logo in pack.logos.all()])
    record(actor, "pack.removed", pack)
    pack.delete()


# --- Taking over ------------------------------------------------------------

def plan(actor, content, pack=None):
    """What the pack has, next to what is here. Each row has a key to pick it by."""
    content = complete(content)
    logos = {logo.key: logo for logo in pack.logos.all()} if pack else {}
    here = {c.name.casefold(): c for c in Category.objects.select_related("logo")}
    known_models, templates = list(Product.objects.all()), list(Template.objects.all())
    products = {(p.category_id, *_identity(p.name, p.manufacturer, p.model_number, p.part_number, p.unit)): p
                for p in known_models}
    # A suggestion from a pack became a template in the update to 1.7, when nobody ever had one.
    from_templates = {(t.category_id, *_identity(*(t.details.get(key, "pcs" if key == "unit" else "")
                                                   for key in Product.IDENTITY))) for t in templates}
    names = {(one.category_id, one.name.casefold()) for one in [*known_models, *templates]}
    template_names = {(t.category_id, t.name.casefold()) for t in templates}
    numbers = {p.model_number.casefold() for p in known_models if p.model_number}
    kinds = {label.casefold(): kind for label, kind in Attribute.objects.values_list("label", "kind")}
    groups = {name.casefold() for name in Group.objects.values_list("name", flat=True)}
    places = {tuple(part.casefold() for part in place)
              for place in Location.objects.values_list("room", "cabinet", "spot")}
    known = {row["name"].casefold() for row in content["categories"]} | set(here)
    result = {"categories": [], "groups": [], "templates": [], "models": [], "locations": []}
    for number, row in enumerate(content["categories"]):
        category, logo = here.get(row["name"].casefold()), logos.get(row["logo"])
        # Only for showing: the same object that a saved category would be.
        looks = Category(name=row["name"], icon=row["icon"], colour=row["colour"], logo=logo)
        other_looks = category and (category.icon, category.colour, category.logo_id) != (
            row["icon"], row["colour"], logo.pk if logo else None)
        result["categories"].append({
            "key": f"category-{number}", "looks_key": f"looks-{number}" if other_looks else "", "row": row,
            "looks": looks, "here": category, "note": _category_note(row)})
    for number, row in enumerate(content["groups"]):
        result["groups"].append({"key": f"group-{number}", "row": row, "here": row["name"].casefold() in groups,
                                 "note": row["description"]})
    for number, row in enumerate(content["templates"]):
        category = here.get(row["category"].casefold())
        result["templates"].append({
            "key": f"template-{number}", "row": row, "note": _settings_note(row),
            "here": bool(category or not row["category"]) and (
                category.pk if category else None, row["name"].casefold()) in template_names,
            "missing": row["category"].casefold() not in known | {""}, "clash": _clash(row, kinds)})
    for number, row in enumerate(content["models"]):
        category = here.get(row["category"].casefold())
        identity = category and (category.pk, *_identity(*(row[k] for k in (
            "name", "brand", "model_number", "part_number", "unit"))))
        product = products.get(identity)
        there = product is not None or identity in from_templates
        versions = [_version_name(version, row["settings"]["attributes"]) for version in row["versions"]]
        # “Cable” with the version “2 m” is “Cable 2 m” for somebody who had it before there were versions.
        alike = [row["name"], *(f"{row['name']}{between}{version}" for version in versions for between in (" ", ", ")),
                 *(f"{version} {row['name']}" for version in versions)]
        more = _new_versions(row, product, versions) if product is not None and versions else []
        result["models"].append({
            "key": f"model-{number}", "row": row, "here": there,
            "versions_key": f"versions-{number}" if more and actor.can("items.edit") else "", "product": product,
            "new_versions": more,
            # Probably the same thing, typed with more or fewer details. People decide that themselves.
            "similar": not there and bool(category and any((category.pk, name.casefold()) in names for name in alike)
                                          or row["model_number"] and row["model_number"].casefold() in numbers),
            "missing": row["category"].casefold() not in known, "clash": _clash(row, kinds), "note": "; ".join(filter(None, [
                ", ".join(filter(None, [row["brand"], row["model_number"], row["part_number"]])),
                f"versions: {', '.join(versions)}" if versions else ""]))})
    for number, row in enumerate(content["locations"]):
        path = (row["room"], row["cabinet"], row["spot"])
        result["locations"].append({"key": f"location-{number}", "row": row, "name": ", ".join(filter(None, path)),
                                    "here": tuple(part.casefold() for part in path) in places, "note": ""})
    allowed = {"models": actor.can("items.add"), "locations": actor.can("locations.manage"),
               "templates": actor.can("templates.manage")}
    for part, rows in result.items():
        for entry in rows:
            entry.setdefault("name", entry["row"].get("name"))
            entry["can"] = not (entry["here"] or entry.get("missing") or entry.get("clash")) and allowed.get(part, True)
    return result


def _clash(row, kinds):
    """An attribute that is here already, but as something else, such as “Size” as a number."""
    return next((own["label"] for own in row["settings"].get("attributes", [])
                 if kinds.get(own["label"].casefold(), own["kind"]) != own["kind"]), "")


def _new_versions(row, product, names):
    """The versions of a model that is here already which it doesn't have. None if it makes them in another way."""
    splitting = [own["label"].casefold() for own in row["settings"]["attributes"] if own["level"] == "version"]
    if splitting != [own.label.casefold() for own in product.own_attributes(ProductAttribute.Level.VERSION)]:
        return []
    known = {variant.name.casefold() for variant in product.variants.all()}
    return [name for name in names if name.casefold() not in known]


def brand_of(row):
    """Who makes a model or a template of a pack, or nothing."""
    return row.get("brand") or row.get("details", {}).get("brand", "")


def brands(*contents):
    """{maker: how many models and templates}, in the order of the alphabet."""
    names, found = {}, {}
    for content in contents:
        for row in [*content.get("templates", []), *content["models"]]:
            if brand := brand_of(row):
                name = names.setdefault(brand.casefold(), brand)
                found[name] = found.get(name, 0) + 1
    return dict(sorted(found.items(), key=lambda pair: pair[0].casefold()))


def _settings_note(row):
    words = {Product.Follow.LABEL: "only a label", Product.Follow.COUNTED: "counted", Product.Follow.PIECES: "piece by piece"}
    settings = row["settings"]
    return "; ".join(filter(None, [brand_of(row), words.get(settings.get("tracking")), ", ".join(
        own["label"] for own in settings.get("attributes", []))]))


def _identity(*values):
    return [value.casefold() for value in values]


def _category_note(row):
    parts = ["followed piece by piece" if row["tracking"] == "pieces" else "only counted"]
    if row["details"]:
        parts.append("details: " + ", ".join(own["label"] for own in row["details"]))
    return "; ".join(parts)


def count_new(planned):
    return sum(entry["can"] for rows in planned.values() for entry in rows)


@transaction.atomic
def take_over(actor, content, pack, chosen):
    """Add the chosen rows that aren't here yet. Returns how many of each were added."""
    actor.require("catalogue.manage")
    content = complete(content)
    planned, chosen = plan(actor, content, pack), set(chosen)
    done = {"categories": 0, "groups": 0, "templates": 0, "models": 0, "versions": 0, "locations": 0, "looks": 0}
    here, library = {}, {row["label"].casefold(): row["choices"] for row in content["attributes"]}
    wanted = {e["row"]["category"].casefold() for part in ("templates", "models") for e in planned[part]
              if e["can"] and e["key"] in chosen} - {""}
    for entry in planned["categories"]:
        row, looks, name = entry["row"], entry["looks"], entry["row"]["name"].casefold()
        if entry["here"]:
            if entry["looks_key"] and entry["looks_key"] in chosen:
                _save(row["name"], services.save_entry, actor, Category, entry["here"], icon=row["icon"],
                      colour=row["colour"], logo=looks.logo)
                done["looks"] += 1
        elif entry["key"] in chosen or name in wanted:  # a model or template brings its category along
            here[name] = _save(row["name"], services.save_entry, actor, Category, name=row["name"], icon=row["icon"],
                               colour=row["colour"], logo=looks.logo, tracking=row["tracking"], details=row["details"],
                               **{ASKED[key]: NEEDS[need] for key, need in row["fields"].items()})
            done["categories"] += 1
    for entry in planned["groups"]:
        if entry["can"] and entry["key"] in chosen:
            _save(entry["row"]["name"], services.save_entry, actor, Group, **entry["row"])
            done["groups"] += 1
    for entry in planned["locations"]:
        if entry["can"] and entry["key"] in chosen:
            _save(entry["name"], services.save_entry, actor, Location, **entry["row"])
            done["locations"] += 1
    if wanted:
        here = {c.name.casefold(): c for c in Category.objects.all()}
    for entry in planned["templates"]:
        row = entry["row"]
        if entry["can"] and entry["key"] in chosen:
            _save(row["name"], setups.save_template, actor, name=row["name"], setup=_setup(row, library),
                  category=here[row["category"].casefold()] if row["category"] else None,
                  details={MODEL_FIELDS.get(key, key): value for key, value in row["details"].items()})
            done["templates"] += 1
    for entry in planned["models"]:
        row = entry["row"]
        if entry["can"] and entry["key"] in chosen:
            details = {"category": here[row["category"].casefold()], "name": row["name"], "low_stock_at": row["low_stock_at"],
                       **{field: row[key] for key, field in MODEL_FIELDS.items()}}
            if row["settings"]:
                product = _save(row["name"], setups.create_product, actor, setup=_setup(row, library), values=row["values"],
                                **details)
                _save(row["name"], _add_versions, actor, product, row["versions"])
            else:
                _save(row["name"], services.create_product, actor, **details)
            done["models"] += 1
        elif entry["versions_key"] and entry["versions_key"] in chosen:
            new = {name.casefold() for name in entry["new_versions"]}
            _save(row["name"], _add_versions, actor, entry["product"], [
                version for version in row["versions"]
                if _version_name(version, row["settings"]["attributes"]).casefold() in new])
            done["versions"] += len(new)
    if any(done.values()):
        record(actor, "pack.used", pack, {k: [None, n] for k, n in done.items() if n}, note=content["name"])
    return done


def _setup(row, library):
    """The settings of a template or model in full: with its number for the alert, and all choices of its attributes."""
    setup = setups.clean_setup(row["settings"])
    setup["alert"]["at"] = row["low_stock_at"]
    for own in setup["attributes"]:
        own["choices"] = setups.clean_choices([*library.get(own["label"].casefold(), []), *own["choices"]])
    return setup


def _add_versions(actor, product, versions):
    keys = {own.label.casefold(): own.key for own in product.own_attributes(ProductAttribute.Level.VERSION)}
    for version in versions:
        variant = setups.version_for(actor, product, {keys[label.casefold()]: v for label, v in version["values"].items()})
        if (version["low_stock_at"], version["alert_on"]) != (None, None):
            setups.update_version(actor, variant, low_stock_at=version["low_stock_at"], alert_on=version["alert_on"])


def _save(name, function, /, *args, **kwargs):
    """Say which row it was about when something is refused. Then nothing at all is added."""
    try:
        return function(*args, **kwargs)
    except ValidationError as exc:
        raise PackError([f"{name}: {message}" for message in exc.messages]) from exc


# --- Sharing ----------------------------------------------------------------

def make(actor, name, *, groups=False, templates=False, models=False, locations=False, brand=""):
    """(file name, bytes) of a pack with this inventory's own lists. No amounts, people or serial numbers.

    With a brand, only the models and templates of that maker are in it, and the categories that those need.
    """
    actor.require("catalogue.manage")
    actor.require("inventory.export")
    slug = _slug(name, "lists")
    pictures, pack = {}, check_empty(slug, name)
    if slug in built_in():
        pack["id"] = f"{slug[:55]}-own"
    products = Product.objects.current().filter(category__is_archived=False)
    starts = Template.objects.active().exclude(category__is_archived=True)
    categories = Category.objects.active()
    if brand:
        products, starts = products.filter(manufacturer__iexact=brand), starts.filter(details__manufacturer__iexact=brand)
        categories = categories.filter(Q(pk__in=products.values("category") if models else [])
                                       | Q(pk__in=starts.values("category") if templates else []))
    for category in categories.select_related("logo").prefetch_related("fields"):
        source, key = category.image or (category.logo and category.logo.image), ""
        if source:
            key = _slug(category.name, "logo")
            key = key if key not in pictures else f"{key[:45]}-{category.pk}"
            try:
                with source.open("rb") as stream:
                    pictures[key] = clean_category_logo(stream.read()).read()
                pack["logos"].append({"id": key, "name": category.name, "picture": f"pictures/{key}.png"})
            except (FileNotFoundError, ValidationError):
                key = ""
        pack["categories"].append(_share_category(category, key))
    if groups:
        pack["groups"] = list(Group.objects.active().values("name", "description"))
    library = {}
    if templates:
        for template in starts.select_related("category"):
            setup = setups.clean_setup(template.setup)
            pack["templates"].append({
                "name": template.name, "category": template.category.name if template.category else "",
                "details": {key: template.details[field] for key, field in {"name": "name", **MODEL_FIELDS}.items()
                            if template.details.get(field)}, **_share_settings(setup, library)})
    if models:
        for product in products.select_related("category").prefetch_related("attributes__attribute", "variants"):
            pack["models"].append(_share_model(product, library))
    pack["attributes"] = list(library.values())
    if locations:
        pack["locations"] = list(Location.objects.active().values("room", "cabinet", "spot", "kind"))
    record(actor, "pack.made", note=name)
    return _write(pack, pictures, FORMAT_VERSION)


def _share_category(category, logo=""):
    words = {need: word for word, need in NEEDS.items()}
    return {"name": category.name, "icon": category.icon, "logo": logo, "colour": category.colour,
            "tracking": category.tracking, "fields": {k: words[getattr(category, field)] for k, field in ASKED.items()},
            "details": [{"label": own.label, "kind": own.kind, "required": own.required, "warn_days": own.warn_days}
                        for own in category.fields.all()]}


def _share_settings(setup, library):
    """{"settings", "low_stock_at"} of a setup. Its attributes go into the library as well, with their choices."""
    low, setup["alert"]["at"] = setup["alert"]["at"], None
    for own in setup["attributes"]:
        row = library.setdefault(own["label"].casefold(), {"label": own["label"], "kind": own["kind"], "choices": []})
        row["choices"], own["choices"] = setups.clean_choices([*row["choices"], *own["choices"]]), []
    return {"settings": setup if setup != setups.clean_setup({}) else {}, "low_stock_at": low}


def _share_model(product, library):
    setup = {**setups.setup_of(product), "locks": []}
    if setup["alert"]["scope"] == Product.Scope.PLACE:
        setup["alert"]["scope"] = Product.Scope.TOTAL.value  # the place stays here
    values = {own.label: own.value for own in product.own_attributes(ProductAttribute.Level.ITEM) if own.value}
    for own in setup["attributes"]:  # one that was made required later may still be empty
        own["required"] = own["required"] and (own["level"] != "item" or own["label"] in values)
    splitting = product.own_attributes(ProductAttribute.Level.VERSION)
    versions = [{"values": {own.label: variant.values[own.key] for own in splitting if variant.values.get(own.key)},
                 "low_stock_at": variant.low_stock_at,
                 "alert_on": variant.alert_on} for variant in product.variants.all()
                if not variant.is_archived and all(
                    variant.values.get(own.key) for own in splitting if own.required)]
    return {"name": product.name, "category": product.category.name,
            **{key: getattr(product, field) for key, field in MODEL_FIELDS.items()},
            **_share_settings(setups.clean_setup(setup), library), "values": values, "versions": versions}


def download(content, pack):
    """The file that gives this same pack back when it is added somewhere else."""
    pictures = {logo.key: _bytes(logo) for logo in pack.logos.all()} if pack else {}
    return _write(content, pictures)


def _as_file(content, version=None):
    """The JSON of a pack: without what is empty or as usual. It stays in version 1 when it has nothing new."""
    content = complete(content)
    newer = content["attributes"] or content["templates"] or any(row["settings"] for row in content["models"]) or any(
        own["warn_days"] is not None for row in content["categories"] for own in row["details"])
    kinds = {row["label"].casefold() for row in content["attributes"]}
    lean = {key: value for key, value in content.items() if value not in ("", [])}
    for part in ("categories", "groups", "templates", "models", "locations"):
        if part in lean:
            lean[part] = [_lean({**row, "settings": _lean_settings(row.get("settings"), kinds),
                                 "versions": [_lean_version(own, _splitting(row)) for own in row.get("versions", [])]})
                          for row in lean[part]]
    if "attributes" in lean:
        lean["attributes"] = [_lean({**row, "choices": _lean_choices(row["choices"])}) for row in lean["attributes"]]
    return {"format": FORMAT, "format_version": version or (FORMAT_VERSION if newer else 1), **lean}


def _lean(row, usual=()):
    """Without what is empty, and without the (key, value) pairs that go without saying."""
    return {key: [_lean(own) if isinstance(own, dict) else own for own in value] if isinstance(value, list) else value
            for key, value in row.items() if value not in ("", None, {}, []) and (key, value) not in usual}


def _lean_choices(choices):
    return [own if own["colour"] else own["name"] for own in choices]


def _splitting(row):
    return sum(own["level"] == "version" for own in row["settings"].get("attributes", []))


def _lean_version(version, splitting):
    return next(iter(version["values"].values())) if splitting == len(version["values"]) == 1 and (
        version["low_stock_at"], version["alert_on"]) == (None, None) else _lean(version)


def _lean_settings(settings, kinds):
    if not settings:
        return {}
    return _lean({
        **settings, "alert": _lean({"on": settings["alert"]["on"], "scope": settings["alert"]["scope"]},
                                   [("on", True), ("scope", "total")]),
        "conditions": [_lean({key: value for key, value in own.items() if key != "id"}, [
            ("meaning", "fine"), ("counts", own["meaning"] != "none"), ("stops", False)]) for own in settings["conditions"]],
        "attributes": [_lean({**own, "choices": _lean_choices(own["choices"]),
                              "kind": "" if own["label"].casefold() in kinds else own["kind"]},
                             [("kind", "text"), ("level", "item"), ("required", own["level"] == "version")])
                       for own in settings["attributes"]],
    }, [("batches", False)])


def _write(content, pictures, version=None):
    text = json.dumps(_as_file(content, version), ensure_ascii=False, indent=2) + "\n"
    if not content["logos"]:
        return f"{content['id']}.json", text.encode()
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("pack.json", text)
        for row in content["logos"]:
            archive.writestr(row["picture"], pictures[row["id"]])
    return f"{content['id']}.zip", out.getvalue()
