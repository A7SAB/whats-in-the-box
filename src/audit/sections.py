"""The parts of the audit log: which kind each action is, and which kinds stand together."""
from .log import ACTIONS

# Actions whose kind isn't the word before the dot. Who has a thing is asked for on its own.
KIND_OF = {
    "logout": "login",
    **dict.fromkeys(["item.lent", "item.taken", "item.given", "item.passed", "item.returned", "item.closed"], "loan"),
}
SECTIONS = [  # key, label, icon, its kinds
    ("items", "Items and stock", "package", [
        ("item", "Items"), ("product", "Models"), ("version", "Versions"), ("attachment", "Files")]),
    ("loans", "Taken and returned", "hand-helping", [("loan", "Taken and returned")]),
    ("setup", "Places and lists", "map-pin", [
        ("location", "Locations"), ("category", "Categories"), ("group", "Groups"), ("template", "Templates"),
        ("attribute", "Attributes"), ("pack", "Packs"), ("itemtype", "Object types (before 1.4)")]),
    ("people", "People and sign-in", "users", [
        ("login", "Signing in"), ("user", "Users"), ("role", "Roles"), ("device", "Remembered devices"),
        ("password", "Password changes"), ("2fa", "Two-step sign-in")]),
    ("system", "System and reports", "settings", [
        ("settings", "Settings"), ("backup", "Backups"), ("inventory", "Import and export"), ("report", "Reports"),
        ("labels", "Labels"), ("upgrade", "Changes made by an update")]),
]
SECTION_OF = {kind: key for key, _, _, kinds in SECTIONS for kind, _ in kinds}
ICONS = {key: icon for key, _, icon, _ in SECTIONS}


def kind_of(action):
    return KIND_OF.get(action, action.split(".")[0])


def section_of(action):
    """The section of an action, or nothing for one that this version doesn't know."""
    return SECTION_OF.get(kind_of(action), "")


def actions_in(section="", kind=""):
    return [a for a in ACTIONS if (not section or section_of(a) == section) and (not kind or kind_of(a) == kind)]
