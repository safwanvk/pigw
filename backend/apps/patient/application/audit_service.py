from apps.patient.infra.models import AccessLog, PatientRecord


def log_access(patient: PatientRecord, user, ip_address: str) -> AccessLog:
    return AccessLog.objects.create(
        patient=patient,
        user=user,
        ip_address=ip_address,
    )
