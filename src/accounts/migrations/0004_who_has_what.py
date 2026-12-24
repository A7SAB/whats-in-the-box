"""Who may see who has what, for roles that exist already."""
from django.db import migrations

NEW = {"holders.view": "See who has what, and what was given out",
       "holders.manage": "Change owners, manage personal items, and close taken-out entries"}


def grant(apps, schema_editor):
    Role, Capability = apps.get_model("accounts", "Role"), apps.get_model("accounts", "Capability")
    roles = list(Role.objects.all())
    if not roles:
        return  # a new installation; accounts.capabilities fills the roles in
    new = {code: Capability.objects.get_or_create(code=code, defaults={"area": "Inventory", "label": label})[0]
           for code, label in NEW.items()}
    for role in roles:
        if role.slug == "inventory-manager":
            role.capabilities.add(*new.values())
        elif role.capabilities.filter(code="audit.view").exists():  # the audit log has these names already
            role.capabilities.add(new["holders.view"])


class Migration(migrations.Migration):
    dependencies = [("accounts", "0003_labels_and_reports")]
    operations = [migrations.RunPython(grant, migrations.RunPython.noop)]
