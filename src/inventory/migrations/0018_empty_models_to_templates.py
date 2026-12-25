"""Models that nobody ever had become templates. See inventory/upgrade_to_1_7.py."""
from django.core import serializers
from django.db import migrations
from django.db.models import Exists, OuterRef

from inventory.upgrade_to_1_7 import mend_filter, upgrade


def turn(apps, schema_editor):
    def table(name):
        return apps.get_model("inventory", name)

    AuditEvent, Product, Template = apps.get_model("audit", "AuditEvent"), table("Product"), table("Template")
    empty = Product.objects.filter(~Exists(table("Item").objects.filter(product=OuterRef("pk"))))
    if not empty.exists():
        return
    rows = [row for query in (table("Category").objects.all(), table("Location").objects.all(), Template.objects.all(), empty)
            for row in serializers.serialize("python", query.order_by("pk"))]
    known = set(Template.objects.values_list("pk", flat=True))
    new, notes, gone = upgrade(rows)
    updated = Template._meta.get_field("updated_at")
    updated.auto_now = False  # keep the dates
    try:
        Template.objects.bulk_create([_make(Template, row["pk"], row["fields"]) for row in new
                                      if row["model"] == "inventory.template" and row["pk"] not in known], batch_size=1000)
    finally:
        updated.auto_now = True
    Product.objects.filter(pk__in=gone).delete()  # the pictures stay, because the templates have them now
    for saved in table("SavedFilter").objects.filter(query__contains="model="):
        query = mend_filter(saved.query, gone)
        if query != saved.query and len(query) <= 600:
            table("SavedFilter").objects.filter(pk=saved.pk).update(query=query)
    AuditEvent.objects.bulk_create([
        AuditEvent(actor_name="Upgrade to 1.7", source="system", action=action, object_type=kind, object_id=pk,
                   object_label=label[:300], changes=changes, note=note[:300])
        for action, kind, pk, label, changes, note in notes], batch_size=1000)
    with schema_editor.connection.cursor() as cursor:  # the rows above came with their own numbers
        cursor.execute("SELECT setval(pg_get_serial_sequence('inventory_template', 'id'), "
                       "(SELECT COALESCE(MAX(id), 0) + 1 FROM inventory_template), false)")


def _make(model, pk, fields):
    links = {field.name for field in model._meta.fields if field.is_relation}
    return model(pk=pk, **{f"{name}_id" if name in links else name: value for name, value in fields.items()})


class Migration(migrations.Migration):
    dependencies = [("inventory", "0017_ready_templates"), ("audit", "0002_append_only")]
    operations = [migrations.RunPython(turn)]
