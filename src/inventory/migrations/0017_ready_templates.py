"""The templates that a new installation starts with. See inventory/ready_templates.py."""
from django.db import migrations

from inventory.ready_templates import add_ready


def add(apps, schema_editor):
    add_ready(apps.get_model("inventory", "Attribute"), apps.get_model("inventory", "Template"))


class Migration(migrations.Migration):
    dependencies = [("inventory", "0016_modular_items")]
    operations = [migrations.RunPython(add, migrations.RunPython.noop)]
