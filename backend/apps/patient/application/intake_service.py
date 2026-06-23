from datetime import date

from django.db import transaction

from apps.patient.application.fhir import parse_identifiers, parse_name, parse_phone
from apps.patient.application.validators import PatientValidationError, validate_patient_payload
from apps.patient.infra.models import PatientRecord
from apps.patient.infra.tasks import send_welcome_email


def create_patient(payload: dict) -> PatientRecord:
    try:
        validated = validate_patient_payload(payload)
    except PatientValidationError as exc:
        raise exc

    identifiers = parse_identifiers(validated.get("identifier"))
    name = parse_name(validated.get("name"))
    phone = parse_phone(validated.get("telecom"))

    record = PatientRecord(
        fhir_id=validated.get("id", ""),
        family_name=name["family_name"],
        given_names=name["given_names"],
        gender=validated.get("gender", ""),
        birth_date=date.fromisoformat(validated["birthDate"]),
        phone=phone,
        ssn_encrypted=identifiers["ssn"],
        passport_encrypted=identifiers["passport"],
        raw_payload=validated,
    )
    record.save()

    transaction.on_commit(
        lambda: send_welcome_email.delay(str(record.id))
    )
    return record
