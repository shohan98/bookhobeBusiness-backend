"""Operator-only plan provisioning after manual payment verification."""
import argparse
from uuid import UUID

import django
from django.db import transaction

from runtime import configure


def main():
    configure()
    django.setup()
    from bookhobe.models import PLAN_LIMITS, Provider

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider_id", type=UUID)
    parser.add_argument("plan", choices=PLAN_LIMITS)
    args = parser.parse_args()
    with transaction.atomic():
        try:
            provider = Provider.objects.select_for_update().get(pk=args.provider_id)
        except Provider.DoesNotExist:
            parser.error("No matching provider.")
        _, limit = PLAN_LIMITS[args.plan]
        if args.plan == "free" and provider.profile.get("branches"):
            parser.error("Remove extra branches before switching to the Free plan.")
        if limit is not None and provider.members.filter(role="moderator").count() > limit:
            parser.error(f"Reduce active moderators to {limit} before switching plans.")
        provider.plan = args.plan
        provider.save(update_fields=["plan"])
        print(f"{provider.pk} now uses {provider.plan}.")


if __name__ == "__main__":
    main()
