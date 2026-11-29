from datetime import timedelta

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Account, Device, UsageLog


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

    def test_duplicate_daily_usage_submission_is_rejected(self):
        today = timezone.localdate()
        UsageLog.objects.create(
            device=self.device,
            usage_date=today,
            data_used_mb="100.00",
        )

        response = self.client.post(
            reverse("accounts:usage_create", args=[self.device.pk]),
            {"usage_date": today.isoformat(), "data_used_mb": "125.00"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already exists for this device")
        self.assertEqual(
            UsageLog.objects.filter(device=self.device, usage_date=today).count(),
            1,
        )

    def test_database_rejects_duplicate_device_date_pair(self):
        today = timezone.localdate()
        UsageLog.objects.create(
            device=self.device,
            usage_date=today,
            data_used_mb="100.00",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                UsageLog.objects.create(
                    device=self.device,
                    usage_date=today,
                    data_used_mb="150.00",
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
