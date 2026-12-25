"""Attributes that make versions had to be filled in for every version. Now that is a choice, so the ones that are
here already say so. For the migration, and for a backup that was made before it."""


def ask_always(ProductAttribute, Template):
    ProductAttribute.objects.filter(level="version").update(required=True)
    for template in Template.objects.all():
        rows = [row for row in (template.setup or {}).get("attributes", []) if row.get("level") == "version"]
        if any(not row.get("required") for row in rows):
            for row in rows:
                row["required"] = True
            Template.objects.filter(pk=template.pk).update(setup=template.setup)
