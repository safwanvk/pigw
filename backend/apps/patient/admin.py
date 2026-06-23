from django.contrib import admin

from apps.patient.infra.models import AccessLog, PatientRecord


@admin.register(PatientRecord)
class PatientRecordAdmin(admin.ModelAdmin):
    list_display = ("fhir_id", "family_name", "birth_date", "created_at")
    search_fields = ("fhir_id", "family_name")
    readonly_fields = ("raw_payload", "created_at")


@admin.register(AccessLog)
class AccessLogAdmin(admin.ModelAdmin):
    list_display = ("patient", "user", "ip_address", "accessed_at")
    readonly_fields = ("patient", "user", "ip_address", "accessed_at")
