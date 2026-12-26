"""Each model gets its own list of choices for an attribute. See inventory/own_choices.py."""
from django.db import migrations, models

from inventory.own_choices import give_own_choices


def divide(apps, schema_editor):
    tables = [apps.get_model("inventory", name) for name in ("ProductAttribute", "Variant", "Item")]
    give_own_choices(*tables, dict(apps.get_model("inventory", "Attribute").objects.values_list("pk", "choices")))


class Migration(migrations.Migration):
    dependencies = [("inventory", "0019_versions_always_asked")]
    operations = [
        migrations.AddField("productattribute", "choices", models.JSONField(blank=True, default=list)),
        migrations.RunPython(divide, migrations.RunPython.noop),
        migrations.RemoveField("attribute", "choices")]
