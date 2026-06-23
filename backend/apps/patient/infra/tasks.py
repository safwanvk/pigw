import logging

from celery import shared_task
from django.core.mail import send_mail

from apps.patient.infra.models import PatientRecord

logger = logging.getLogger(__name__)


@shared_task
def send_welcome_email(patient_record_id: str):
    try:
        record = PatientRecord.objects.get(pk=patient_record_id)
    except PatientRecord.DoesNotExist:
        logger.warning("PatientRecord %s not found for welcome email", patient_record_id)
        return

    given = " ".join(record.given_names)
    subject = "Welcome to our care network"
    message = (
        f"Hello {given} {record.family_name},\n\n"
        f"Your patient record ({record.fhir_id}) has been registered successfully."
    )
    send_mail(
        subject=subject,
        message=message,
        from_email=None,
        recipient_list=["patient@example.com"],
        fail_silently=False,
    )
    logger.info("Welcome email sent for patient %s", patient_record_id)
