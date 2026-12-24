"""Every location gets its own label code, and categories take over the serial number rule."""
import secrets

from django.db import migrations
from django.db.models import Sum

ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def fill(apps, schema_editor):
    Category, Item, ItemType, Loan, Location = (
        apps.get_model("inventory", name) for name in ("Category", "Item", "ItemType", "Loan", "Location"))
    for location in Location.objects.all():
        location.code = "".join(secrets.choice(ALPHABET) for _ in range(10))
        location.save(update_fields=["code"])

    lent = dict(Loan.objects.filter(returned_at=None).order_by().values_list("item").annotate(Sum("quantity")))
    for category in Category.objects.select_related("default_type"):
        items = list(Item.objects.filter(group__category=category).annotate(total=Sum("stock__quantity")))
        serials = [item.serial_number.lower() for item in items]
        kind = category.default_type
        if kind and kind.one_of_a_kind:
            # Only demand what the existing items already have. Empty categories stay optional,
            # so that a spreadsheet with “Catalyst 9200, 2 pieces” can still be imported.
            ready = (bool(items) and all(serials) and len(set(serials)) == len(serials)
                     and all((item.total or 0) + lent.get(item.pk, 0) <= 1 for item in items))
            category.serial_numbers = "required" if ready else "optional"
        else:
            category.serial_numbers = "optional" if any(serials) else "hidden"
        category.save(update_fields=["serial_numbers"])

    # The built-in Device type no longer has to insist: the category decides. It stays strict
    # where some of its items are in a category that doesn't ask.
    device = ItemType.objects.filter(name="Device", one_of_a_kind=True).first()
    if device and not device.items.exclude(group__category__serial_numbers="required").exists():
        device.one_of_a_kind, device.need_serial_number = False, "optional"
        device.description = "Equipment such as switches and laptops, with its brand and model."
        device.save()


class Migration(migrations.Migration):
    dependencies = [("inventory", "0006_serials_and_label_codes")]
    operations = [migrations.RunPython(fill, migrations.RunPython.noop)]
