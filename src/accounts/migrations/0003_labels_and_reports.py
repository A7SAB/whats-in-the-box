"""New permissions for the built-in roles that already did the matching work."""
from django.db import migrations

NEW = {"labels.print": "Print labels", "reports.send": "Send reports by email"}


def grant(apps, schema_editor):
    Role, Capability = apps.get_model("accounts", "Role"), apps.get_model("accounts", "Capability")
    roles = list(Role.objects.all())
    if not roles:
        return  # a new installation; accounts.capabilities fills the roles in
    new = {code: Capability.objects.get_or_create(code=code, defaults={"area": "Inventory", "label": label})[0]
           for code, label in NEW.items()}
    for role in roles:
        held = set(role.capabilities.values_list("code", flat=True))
        if "locations.manage" in held:  # these roles could already print labels
            role.capabilities.add(new["labels.print"])
        if role.slug in ("standard-user", "inventory-manager") and "inventory.export" in held:
            role.capabilities.add(new["reports.send"])


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_wider_standard_user")]
    operations = [migrations.RunPython(grant, migrations.RunPython.noop)]
