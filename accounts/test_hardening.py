from datetime import timedelta

from django.test import RequestFactory, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .models import Account, Device, UsageLog
from .views import custom_500


class DailyUsageIntegrityTests(TestCase):
    def setUp(self):
        self.owner = Account.objects.create(
            username="dailyowner",
            email="dailyowner@example.com",
            password="unused",
        )
        self.device = Device.objects.create(
            user=self.owner,
            device_name="Daily Usage Laptop",
            device_type="Laptop",
            mac_address="AA:BB:CC:DD:EE:91",
        )
        session = self.client.session
        session["account_id"] = self.owner.pk
        session.save()

    def test_multiple_usage_readings_on_same_date_are_allowed(self):
        today = timezone.localdate()
        first = self.client.post(
            reverse("accounts:usage_create", args=[self.device.pk]),
            {"usage_date": today.isoformat(), "data_used_mb": "100.00"},
        )
        second = self.client.post(
            reverse("accounts:usage_create", args=[self.device.pk]),
            {"usage_date": today.isoformat(), "data_used_mb": "125.00"},
        )

        self.assertRedirects(first, reverse("accounts:usage_list", args=[self.device.pk]))
        self.assertRedirects(second, reverse("accounts:usage_list", args=[self.device.pk]))
        self.assertEqual(
            UsageLog.objects.filter(device=self.device, usage_date=today).count(),
            2,
        )

    def test_distinct_daily_usage_dates_are_allowed(self):
        today = timezone.localdate()
        UsageLog.objects.create(
            device=self.device,
            usage_date=today - timedelta(days=1),
            data_used_mb="100.00",
        )
        UsageLog.objects.create(
            device=self.device,
            usage_date=today,
            data_used_mb="125.00",
        )

        self.assertEqual(UsageLog.objects.filter(device=self.device).count(), 2)



class ErrorPageTests(TestCase):
    @override_settings(DEBUG=False)
    def test_unknown_url_returns_custom_404_page(self):
        response = self.client.get("/this-page-does-not-exist/")

        self.assertEqual(response.status_code, 404)
        self.assertContains(response, "404 — Page not found", status_code=404)

    def test_custom_500_view_returns_generic_server_error_page(self):
        request = RequestFactory().get("/")
        response = custom_500(request)

        self.assertEqual(response.status_code, 500)
        self.assertContains(response, "500 — Something went wrong", status_code=500)


from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .models import Account, Alert, Device, UsageLog


class AccessAndDatabaseIntegrityTests(TestCase):
    def setUp(self):
        self.owner = Account.objects.create(
            username="integrityowner",
            email="integrityowner@example.com",
            password="unused",
        )
        self.device = Device.objects.create(
            user=self.owner,
            device_name="Integrity Test Device",
            device_type="Laptop",
            mac_address="AA:BB:CC:DD:EE:92",
        )
        session = self.client.session
        session["account_id"] = self.owner.pk
        session.save()

    def test_logout_rejects_get_requests(self):
        response = self.client.get(reverse("accounts:logout"))

        self.assertEqual(response.status_code, 405)
        self.assertIn("account_id", self.client.session)

    def test_device_removal_rejects_get_requests(self):
        response = self.client.get(
            reverse("accounts:device_delete", args=[self.device.pk])
        )

        self.assertEqual(response.status_code, 405)
        self.device.refresh_from_db()
        self.assertEqual(self.device.status, Device.STATUS_ACTIVE)

    def test_alert_acknowledgement_rejects_get_requests(self):
        alert = Alert.objects.create(
            device=self.device,
            usage_amount="250.00",
            baseline_average="100.00",
        )

        response = self.client.get(
            reverse("accounts:alert_acknowledge", args=[alert.pk])
        )

        self.assertEqual(response.status_code, 405)
        alert.refresh_from_db()
        self.assertEqual(alert.status, Alert.STATUS_UNREAD)

    def test_database_rejects_negative_usage_even_without_form_validation(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                UsageLog.objects.create(
                    device=self.device,
                    usage_date=timezone.localdate(),
                    data_used_mb="-1.00",
                )
