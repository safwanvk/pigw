import uuid

from django.db import models

from apps.patient.infra.fields import EncryptedTextField


class PatientRecord(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    fhir_id = models.CharField(max_length=255, db_index=True)
    family_name = models.CharField(max_length=255, blank=True, default="")
    given_names = models.JSONField(default=list)
    gender = models.CharField(max_length=32, blank=True, default="")
    birth_date = models.DateField()
    phone = models.CharField(max_length=64, blank=True, default="")
    ssn_encrypted = EncryptedTextField(blank=True, null=True)
    passport_encrypted = EncryptedTextField(blank=True, null=True)
    raw_payload = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.fhir_id} ({self.id})"
