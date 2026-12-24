"""Default categories, each with a "General" group so items can be added at once."""
from django.db import migrations

DEFAULTS = [
    ("Switches", "ethernet-port", "blue"),
    ("Firewalls", "brick-wall-shield", "red"),
    ("Access Points", "wifi", "teal"),
    ("Miscellaneous", "package", "slate"),
    ("Stationery", "pencil-ruler", "purple"),
    ("Cable Management", "cable", "orange"),
]


def add_defaults(apps, schema_editor):
    Category = apps.get_model("inventory", "Category")
    Group = apps.get_model("inventory", "Group")
    if Category.objects.exists():
        return
    for name, icon, colour in DEFAULTS:
        Group.objects.create(category=Category.objects.create(name=name, icon=icon, colour=colour), name="General")


class Migration(migrations.Migration):
    dependencies = [("inventory", "0001_initial")]
    operations = [migrations.RunPython(add_defaults, migrations.RunPython.noop)]
