"""The complete list of things a person can be allowed to do.

Viewing and searching the inventory needs no capability: every active account
can do that. Everything else is listed here, checked in the service layer, and
grantable through a role or directly to one person.
"""

CAPABILITIES = [
    ("boxes.use", "Inventory", "Put, take and check by scanning a QR label"),
    ("items.add", "Inventory", "Add items"),
    ("items.edit", "Inventory", "Edit item details, photos and files"),
    ("stock.update", "Inventory", "Change quantities and move stock"),
    ("items.delete", "Inventory", "Archive and delete items"),
    ("inventory.import", "Inventory", "Import from CSV"),
    ("inventory.export", "Inventory", "Make reports and export to CSV"),
    ("reports.send", "Inventory", "Send reports by email"),
    ("labels.print", "Inventory", "Print labels"),
    ("catalogue.manage", "Inventory", "Manage categories and groups"),
    ("templates.manage", "Inventory", "Manage templates, and change what they lock"),
    ("locations.manage", "Inventory", "Manage locations"),
    ("holders.view", "Inventory", "See who has what, and what was given out"),
    ("holders.manage", "Inventory", "Change owners, manage personal items, and close taken-out entries"),
    ("users.manage", "Administration", "Create, edit and deactivate users"),
    ("roles.manage", "Administration", "Manage roles and grant extra permissions"),
    ("audit.view", "Administration", "View the audit log"),
    ("backups.manage", "Administration", "Create and download backups"),
    ("settings.manage", "Administration", "Change settings"),
]
ALL = frozenset(code for code, _, _ in CAPABILITIES)
ADMINISTRATIVE = frozenset(code for code, area, _ in CAPABILITIES if area == "Administration")

# What a remembered phone may do without the password being typed again.
REMEMBERED = frozenset({"boxes.use", "stock.update", "items.add", "labels.print", "holders.view"})

ADMINISTRATOR, MANAGER, STANDARD, VIEWER = "administrator", "inventory-manager", "standard-user", "view-only"
# Standard Users run the whole inventory. They lack the "Administration" area, templates, and what is about other people.
ABOUT_PEOPLE = frozenset({"holders.view", "holders.manage"})
TEMPLATES = frozenset({"templates.manage"})  # a lock is only useful if not everybody can open it
EVERYDAY = ALL - ADMINISTRATIVE - ABOUT_PEOPLE - TEMPLATES
DEFAULT_ROLES = [
    (ADMINISTRATOR, "Administrator", "Full access to everything, including accounts and roles.", ALL),
    (MANAGER, "Inventory Manager", "Like a Standard User, and manages templates, sees who has what and the audit log.",
     EVERYDAY | ABOUT_PEOPLE | TEMPLATES | {"audit.view"}),
    (STANDARD, "Standard User", "Runs the inventory. No access to accounts, roles or system settings.", EVERYDAY),
    (VIEWER, "View Only", "Searches and looks. Can't change anything.", frozenset()),
]


def sync_capabilities(**kwargs):
    """Runs after every migration, so upgrades can introduce capabilities.

    Default roles are only filled in when first created; later changes made by
    an administrator are left alone. Administrator always holds everything.
    """
    from .models import Capability, Role

    for order, (code, area, label) in enumerate(CAPABILITIES):
        Capability.objects.update_or_create(code=code, defaults={"area": area, "label": label, "order": order})
    Capability.objects.exclude(code__in=ALL).delete()
    for slug, name, description, codes in DEFAULT_ROLES:
        role, created = Role.objects.get_or_create(
            slug=slug, defaults={"name": name, "description": description, "is_builtin": True})
        if created or slug == ADMINISTRATOR:
            role.capabilities.set(Capability.objects.filter(code__in=codes))
