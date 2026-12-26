"""People don't take their own things any more, and somebody can get a thing straight from its owner."""
import django.db.models.deletion
from django.db import migrations, models

from inventory.own_loans import end_own_loans


def end(apps, schema_editor):
    end_own_loans(apps.get_model("inventory", "Loan"))


class Migration(migrations.Migration):
    dependencies = [("inventory", "0019_versions_always_asked")]
    operations = [
        migrations.RunPython(end, migrations.RunPython.noop),
        migrations.AlterField("loan", "source", models.ForeignKey(
            blank=True, null=True, on_delete=django.db.models.deletion.PROTECT, related_name="+", to="inventory.location")),
    ]
