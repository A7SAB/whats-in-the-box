"""The built-in object types. Existing items become “General item”."""
from django.db import migrations

TYPES = [
    ("General item", {"description": "Anything without special rules."}),
    ("Device", {"description": "Equipment tracked one by one, such as switches and laptops.", "one_of_a_kind": True,
                "need_serial_number": "required", "need_manufacturer": "required", "need_model_number": "required"}),
    ("Consumable", {"description": "Things that get used up, such as paper and markers.", "need_serial_number": "hidden",
                    "need_model_number": "hidden"}),
]
USUAL = {"Switches": "Device", "Firewalls": "Device", "Access Points": "Device", "Stationery": "Consumable"}


def add_types(apps, schema_editor):
    ItemType, Category, Item = (apps.get_model("inventory", n) for n in ("ItemType", "Category", "Item"))
    made = {name: ItemType.objects.create(name=name, **values) for name, values in TYPES}
    Item.objects.filter(type=None).update(type=made["General item"])
    for category, kind in USUAL.items():
        Category.objects.filter(name=category).update(default_type=made[kind])


class Migration(migrations.Migration):
    dependencies = [("inventory", "0003_types_pictures_loans")]
    operations = [migrations.RunPython(add_types, migrations.RunPython.noop)]
