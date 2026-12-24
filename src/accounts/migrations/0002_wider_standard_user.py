"""Give the built-in roles their 1.1 permissions on installations made with 1.0.

A role that an administrator has already changed is left alone. New
installations have no roles yet at this point; they get theirs from
accounts.capabilities, which also adds the View Only role everywhere.
"""
from django.db import migrations

OLD_MANAGER = {"boxes.use", "items.add", "items.edit", "stock.update", "inventory.import", "inventory.export"}
STANDARD = OLD_MANAGER | {"items.delete", "catalogue.manage", "locations.manage"}
CHANGES = {
    "standard-user": ({"boxes.use"}, STANDARD, "Runs the inventory. No access to accounts, roles or system settings."),
    "inventory-manager": (OLD_MANAGER, STANDARD | {"audit.view"}, "Like a Standard User, and can read the audit log."),
}


def widen(apps, schema_editor):
    Role = apps.get_model("accounts", "Role")
    Capability = apps.get_model("accounts", "Capability")
    for slug, (old, new, description) in CHANGES.items():
        role = Role.objects.filter(slug=slug).first()
        if role and set(role.capabilities.values_list("code", flat=True)) == old:
            role.capabilities.set(Capability.objects.filter(code__in=new))
            role.description = description
            role.save(update_fields=["description"])


class Migration(migrations.Migration):
    dependencies = [("accounts", "0001_initial")]
    operations = [migrations.RunPython(widen, migrations.RunPython.noop)]
