"""The templates a new installation starts with. They are ordinary templates: people can change or delete them."""


def _condition(name, meaning="fine", counts=True, stops=False):
    return {"id": name.lower().replace(" ", "-"), "name": name, "meaning": meaning, "counts": counts, "stops": stops}


def _attribute(label, kind="text", level="item", required=False, choices=(), warn_days=None):
    return {"label": label, "kind": kind, "level": level, "required": required, "warn_days": warn_days,
            "choices": [{"name": name, "colour": colour} for name, colour in choices]}


def _setup(tracking, attributes=(), conditions=(), alert=None, **more):
    """Every setting written out, as `setups.clean_setup` gives it back. A test compares the two."""
    return {"tracking": tracking, "comes_back": None, "alert": alert or {"on": True, "at": None, "scope": "total"},
            "conditions": list(conditions), "attributes": list(attributes), "batches": False, "expiry_days": None,
            "check_days": None, "locks": [], **more}


COLOURS = [("Black", "slate"), ("White", ""), ("Gray", "slate"), ("Red", "red"), ("Orange", "orange"), ("Yellow", "amber"),
           ("Green", "green"), ("Blue", "blue"), ("Purple", "purple"), ("Pink", "pink"), ("Brown", "brown")]
SIZES = [(size, "") for size in ("XS", "S", "M", "L", "XL", "XXL")]
WORKING = [_condition("Good"), _condition("To be repaired", stops=True), _condition("Broken", stops=True)]

READY = {
    "Filament": _setup(
        "counted", alert={"on": True, "at": 1, "scope": "version"},
        attributes=[_attribute("Material", required=True), _attribute("Diameter"),
                    _attribute("Color", "colour", "version", True, COLOURS)],
        conditions=[_condition("Unused"), _condition("Used", counts=False), _condition("Almost empty", counts=False),
                    _condition("Do not have", "none", counts=False)]),
    "Consumable": _setup("label", conditions=[_condition("Exists"), _condition("Running low", "low"),
                                              _condition("None", "none", counts=False)]),
    "Device": _setup("pieces", comes_back=True, conditions=WORKING,
                     attributes=[_attribute("Warranty until", "date", "piece", warn_days=30)]),
    "Tool": _setup("counted", comes_back=True, conditions=WORKING),
    "Chemical": _setup(
        "counted", alert={"on": True, "at": 1, "scope": "total"}, batches=True, expiry_days=30,
        attributes=[_attribute("CAS number"), _attribute("Hazard")],
        conditions=[_condition("Unopened"), _condition("Opened", counts=False), _condition("Almost empty", counts=False),
                    _condition("None", "none", counts=False)]),
    "Clothing": _setup("counted", alert={"on": True, "at": 2, "scope": "version"},
                       attributes=[_attribute("Size", "choice", "version", True, SIZES)]),
}


def add_ready(Attribute, Template):
    """Add those that aren't there. A migration gives its own version of the two tables."""
    for name, setup in READY.items():
        if Template.objects.filter(name__iexact=name, category=None).exists():
            continue
        for row in setup["attributes"]:
            if not Attribute.objects.filter(label__iexact=row["label"]).exists():
                Attribute.objects.create(label=row["label"], kind=row["kind"], choices=row["choices"])
        Template.objects.create(name=name, setup=setup)
