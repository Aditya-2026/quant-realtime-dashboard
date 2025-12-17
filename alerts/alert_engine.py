from datetime import datetime


class AlertEngine:
    def __init__(self, z_threshold=2.0, corr_threshold=0.3):
        self.z_threshold = z_threshold
        self.corr_threshold = corr_threshold

    def check_alerts(self, timestamp, zscore, correlation):
        alerts = []

        if zscore is not None:
            if zscore > self.z_threshold:
                alerts.append(f"Z-SCORE HIGH ({zscore:.2f}) → SHORT SPREAD")
            elif zscore < -self.z_threshold:
                alerts.append(f"Z-SCORE LOW ({zscore:.2f}) → LONG SPREAD")

        if correlation is not None and correlation < self.corr_threshold:
            alerts.append(
                f"LOW CORRELATION ({correlation:.2f}) → DISABLE STRATEGY"
            )

        for alert in alerts:
            print(f"[ALERT {timestamp}] {alert}")

        return alerts
