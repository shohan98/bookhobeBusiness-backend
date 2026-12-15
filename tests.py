from django.test import TestCase
from django.utils import timezone

from bookhobe.tests import account, send


class ReportingTests(TestCase):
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
