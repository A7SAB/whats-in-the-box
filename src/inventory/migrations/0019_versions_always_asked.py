"""What makes versions was always asked. Now it can be optional, so what is here says that it isn't."""
from django.db import migrations

from inventory.always_asked import ask_always


def mark(apps, schema_editor):
    ask_always(apps.get_model("inventory", "ProductAttribute"), apps.get_model("inventory", "Template"))


class Migration(migrations.Migration):
    dependencies = [("inventory", "0018_empty_models_to_templates")]
    operations = [migrations.RunPython(mark, migrations.RunPython.noop)]
