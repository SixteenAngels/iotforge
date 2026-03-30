"""Management command for the legacy anomalies reference package."""

# pyright: reportMissingImports=false, reportMissingModuleSource=false

from django.core.management.base import BaseCommand

from iotforge.constants import SENSORS
from iotforge.features.anomalies.models import Anomaly, AnomalyDetector, get_recent_sensor_data


class Command(BaseCommand):
    help = "Run anomaly detection on recent sensor data"

    def add_arguments(self, parser):
        parser.add_argument("--device", help="Specific device ID to check")
        parser.add_argument("--dry-run", action="store_true", help="Show anomalies without saving")

    def handle(self, *args, **options):
        detector = AnomalyDetector()
        devices_to_check = [options["device"]] if options["device"] else ["esp32-01", "esp8266-01", "rpi-01"]

        total_anomalies = 0
        for device_id in devices_to_check:
            self.stdout.write(f"Checking device: {device_id}")
            for sensor_config in SENSORS.values():
                for field in sensor_config.get("fields", []):
                    sensor_data = get_recent_sensor_data(device_id, field)
                    anomalies = detector.detect_anomalies(sensor_data)
                    for anomaly_data in anomalies:
                        if options["dry_run"]:
                            self.stdout.write(
                                f"  ANOMALY: {anomaly_data['sensor_field']} = {anomaly_data['value']:.2f} "
                                f"(Z={anomaly_data['z_score']:.2f}, {anomaly_data['severity']})"
                            )
                        else:
                            Anomaly.objects.create(**anomaly_data)
                            total_anomalies += 1

        if not options["dry_run"]:
            self.stdout.write(self.style.SUCCESS(f"Created {total_anomalies} anomaly records"))
        else:
            self.stdout.write(f"Found {total_anomalies} potential anomalies (dry run)")
