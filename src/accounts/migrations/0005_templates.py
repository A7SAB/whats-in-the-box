"""Who may manage templates, for roles that exist already."""
from django.db import migrations


def grant(apps, schema_editor):
    Role, Capability = apps.get_model("accounts", "Role"), apps.get_model("accounts", "Capability")
    manager = Role.objects.filter(slug="inventory-manager").first()
    if manager:  # a new installation has no roles yet; accounts.capabilities fills them in
        manager.capabilities.add(Capability.objects.get_or_create(code="templates.manage", defaults={
            "area": "Inventory", "label": "Manage templates, and change what they lock"})[0])


class Migration(migrations.Migration):
    dependencies = [("accounts", "0004_who_has_what")]
    operations = [migrations.RunPython(grant, migrations.RunPython.noop)]
