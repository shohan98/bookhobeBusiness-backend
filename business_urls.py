from django.db.models import Count, Q, Sum, F
from django.urls import path, include
from django.utils import timezone

from bookhobe.http import endpoint, Problem
from bookhobe.catalogue import usage
from bookhobe.models import PLAN_LIMITS, Membership


@endpoint("GET")
def owner_summary(request):
    """Dhaka-month dashboard based on appointment dates, with separate billed usage."""
    member = Membership.objects.select_related("provider").filter(user=request.user, role="owner").first()
    if not member:
        raise Problem("Only the business owner can access financial reports.", 403)
    provider = member.provider
    today = timezone.localdate()
    rows = provider.bookings.filter(date__year=today.year, date__month=today.month, status="confirmed")
    summary = rows.aggregate(
        confirmed=Count("pk"), completed=Count("pk", filter=Q(completed=True)),
        sales=Sum("total", default=0), collected=Sum("paid", default=0),
        outstanding=Sum(F("total") - F("paid"), default=0)
    )
    return {
        **summary,
        "month": today.strftime("%Y-%m"),
        "plan": provider.plan,
        "limit": PLAN_LIMITS[provider.plan][0],
        "usage": usage(provider),
        "byModerator": list(
            rows.filter(source="moderator")
            .values(moderator=F("created_by__email"))
            .annotate(confirmed=Count("pk"), collected=Sum("paid", default=0))
            .order_by("-confirmed")
        ),
    }


urlpatterns = [
    path("api/business/summary", owner_summary),
    path("", include("bookhobe.urls")),
]
