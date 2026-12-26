"""What belongs to somebody is with them, unless it has a place or somebody else has it.

Before, people took their own things and put them back like those of the company. Used by the migration, and
when an older backup is restored.
"""
from django.db.models import F, Q
from django.utils import timezone


def end_own_loans(loans):
    """Close the open entries that say that somebody has their own thing. `loans` is the model."""
    own = Q(holder__isnull=False, holder=F("item__owner")) | Q(
        holder=None, item__owner=None, item__owner_name__gt="", person__iexact=F("item__owner_name"))
    ids = list(loans.objects.filter(own, returned_at=None).values_list("pk", flat=True))
    return loans.objects.filter(pk__in=ids).update(returned_at=timezone.now(), ended="closed")
