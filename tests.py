from io import StringIO
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from bookhobe.tests import account, send
from bookhobe.models import Provider
from set_plan import main as set_plan


class ReportingTests(TestCase):
    def test_downgrade_with_multiple_branches(self):
        provider = Provider.objects.create(
            name="Test", category="sports", plan="starter", profile={"branches": [{"id": "second"}]}
        )
        with patch("sys.argv", ["set_plan.py", str(provider.pk), "free"]), patch("sys.stderr", StringIO()):
            with self.assertRaises(SystemExit) as error:
                set_plan()
            self.assertEqual(error.exception.code, 2)
        provider.refresh_from_db()
        self.assertEqual(provider.plan, "starter")

    def test_payment_totals_and_owner_only_access(self):
        user = account("owner")
        info = {"category": "sports", "name": "Demo pitch", "services": [
            {"id": "A", "name": "Field A", "price": 1700, "duration": 90}
        ]}
        send(user, "business", info, method="put")
        visit = {
            "serviceId": "A", "name": "Customer", "phone": "01800000000",
            "status": "confirmed", "date": timezone.localdate().isoformat(),
            "time": "18:00", "paid": 200,
        }
        send(user, "bookings?scope=business", visit)
        report = user.get("/api/business/summary").json()
        self.assertEqual(report["outstanding"], 1500)
        self.assertEqual(report["usage"], 1)
        self.assertEqual(account("another").get("/api/business/summary").status_code, 403)
