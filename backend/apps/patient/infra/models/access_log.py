from django.conf import settings
from django.db import models

from apps.patient.infra.models.patient_record import PatientRecord


class AccessLog(models.Model):
    patient = models.ForeignKey(
        PatientRecord,
        on_delete=models.CASCADE,
        related_name="access_logs",
    )
    accessed_at = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField()
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="patient_access_logs",
    )

    class Meta:
        ordering = ["-accessed_at"]

    def __str__(self):
        return f"Access to {self.patient_id} at {self.accessed_at}"
