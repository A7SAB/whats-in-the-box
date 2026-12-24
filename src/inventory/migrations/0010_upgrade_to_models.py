"""Combine matching items under one model, and free the groups. See inventory/upgrade_to_1_4.py."""
from django.core import serializers
from django.db import migrations

from inventory.upgrade_to_1_4 import upgrade

OLD = ["ItemType", "TypeField", "Category", "Group", "Location", "Item", "Stock", "Attachment", "Loan"]
RULES = ["tracking", "serial_numbers", "need_description", "need_manufacturer", "need_model_number", "need_part_number"]


def combine(apps, schema_editor):
    def table(name):
        return apps.get_model("inventory", name)

    AuditEvent = apps.get_model("audit", "AuditEvent")
    rows = [row for name in OLD for row in serializers.serialize("python", table(name).objects.order_by("pk"))]
    # Version 1.3 turned “required” on by itself where the old serial numbers allowed it. Only
    # where somebody chose it, which is in the audit log, is it still required.
    chosen = set(AuditEvent.objects.filter(object_type="category", changes__has_key="serial_numbers")
                 .values_list("object_id", flat=True))
    unasked = {pk for pk in table("Category").objects.values_list("pk", flat=True) if pk not in chosen}
    new, notes = upgrade(rows, unasked)
    new = {name: {row["pk"]: row["fields"] for row in new if row["model"] == f"inventory.{name}"}
           for name in ("category", "categoryfield", "group", "product", "item")}

    for pk, fields in new["category"].items():
        table("Category").objects.filter(pk=pk).update(**{name: fields[name] for name in RULES})
    table("CategoryField").objects.bulk_create(
        [_make(table("CategoryField"), pk, fields) for pk, fields in new["categoryfield"].items()])
    updated = table("Product")._meta.get_field("updated_at")
    updated.auto_now = False  # keep the dates of the items
    table("Product").objects.bulk_create(
        [_make(table("Product"), pk, fields) for pk, fields in new["product"].items()], batch_size=1000)
    updated.auto_now = True

    items = {item.pk: item for item in table("Item").objects.all()}
    links = []
    for pk, item in items.items():
        fields = new["item"][pk]
        item.product_id, item.number, item.group_id = fields["product"], fields["number"], None
        item.description, item.extra = fields["description"], fields["extra"]
        links += [table("Item").groups.through(item_id=pk, group_id=group) for group in fields["groups"]]
    table("Item").objects.bulk_update(items.values(), ["product", "number", "group", "description", "extra"],
                                      batch_size=500)
    table("Item").groups.through.objects.bulk_create(links, batch_size=1000)

    dropped = table("Group").objects.exclude(pk__in=new["group"])
    apps.get_model("core", "SiteSettings").objects.filter(unsorted_group__in=dropped).update(unsorted_group=None)
    dropped.delete()
    for pk, fields in new["group"].items():
        table("Group").objects.filter(pk=pk).update(name=fields["name"])

    AuditEvent.objects.bulk_create([
        AuditEvent(actor_name="Upgrade to 1.4", source="system", action=action, object_type=kind, object_id=pk,
                   object_label=label[:300], changes=changes, note=note[:300])
        for action, kind, pk, label, changes, note in notes])
    with schema_editor.connection.cursor() as cursor:  # the rows above came with their own numbers
        cursor.execute("SELECT setval(pg_get_serial_sequence('inventory_categoryfield', 'id'), "
                       "(SELECT COALESCE(MAX(id), 0) + 1 FROM inventory_categoryfield), false)")
        cursor.execute("SELECT setval(pg_get_serial_sequence('inventory_product', 'id'), "
                       "(SELECT COALESCE(MAX(id), 0) + 1 FROM inventory_product), false)")


def _make(model, pk, fields):
    links = {field.name for field in model._meta.fields if field.is_relation}
    return model(pk=pk, **{f"{name}_id" if name in links else name: value for name, value in fields.items()})


class Migration(migrations.Migration):
    dependencies = [("inventory", "0009_models_and_pieces"), ("audit", "0002_append_only"),
                    ("core", "0004_serials_and_label_codes")]
    operations = [migrations.RunPython(combine)]
