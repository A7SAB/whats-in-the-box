"""Every item gets a label code, so that its label can be read without signing in."""
import secrets

from django.db import migrations, models

import inventory.models

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def fill(apps, schema_editor):
    Item = apps.get_model("inventory", "Item")
    items = list(Item.objects.only("pk"))
    for item in items:
        item.code = "".join(secrets.choice(ALPHABET) for _ in range(10))
    Item.objects.bulk_update(items, ["code"], batch_size=500)


class Migration(migrations.Migration):
    dependencies = [("inventory", "0014_who_has_what")]

    operations = [
        migrations.AddField("item", "code", models.CharField(max_length=12, default="", editable=False), preserve_default=False),
        migrations.RunPython(fill, migrations.RunPython.noop),
        migrations.AlterField("item", "code", models.CharField(
            max_length=12, unique=True, default=inventory.models.new_code, editable=False)),
    ]
