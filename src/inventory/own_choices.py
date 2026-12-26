"""Dividing the lists of choices that all items shared.

Until 1.7 the choices belonged to the name of an attribute, so the types of a drill were offered for a cable. Now each
model has its own. Used by migration 0020 and when an older inventory backup is restored. Don't change it later.
"""


def give_own_choices(ProductAttribute, Variant, Item, shared):
    """`shared` has the old lists: {number of the attribute: [{"name", "colour"}]}. A migration gives its own tables.

    A model gets what it uses, and what the template that it was made with offers. When only one model has the
    attribute, nothing in the list can come from another, so it keeps all of it.
    """
    for pk, choices in shared.items():
        uses = list(ProductAttribute.objects.filter(attribute=pk).select_related("attribute", "product__template"))
        for own in uses if choices else ():
            if len(uses) > 1:
                wanted = _used(own, Variant, Item) | _of_template(own)
                own.choices = [choice for choice in choices if choice["name"].casefold() in wanted]
            else:
                own.choices = choices
            own.save(update_fields=["choices"])


def _used(own, Variant, Item):
    key = f"a{own.attribute_id}"
    values = [own.value, *(values.get(key) for values in Variant.objects.filter(product=own.product_id)
                           .values_list("values", flat=True)),
              *(extra.get(key) for extra in Item.objects.filter(product=own.product_id, extra__has_key=key)
                .values_list("extra", flat=True))]
    return {str(value).casefold() for value in values if value}


def _of_template(own):
    template, label = own.product.template, own.attribute.label.casefold()
    return {choice["name"].casefold() for row in (template.setup.get("attributes", []) if template else [])
            if row["label"].casefold() == label for choice in row.get("choices", [])}
