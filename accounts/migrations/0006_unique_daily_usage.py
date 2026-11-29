from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0005_alert"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="usagelog",
            constraint=models.UniqueConstraint(
                fields=("device", "usage_date"),
                name="unique_usage_log_per_device_date",
            ),
        ),
    ]
