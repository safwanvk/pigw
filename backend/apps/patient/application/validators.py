from datetime import date

from django.utils import timezone

class PatientValidationError(Exception):
    def __init__(self, detail):
        self.detail = detail


def _parse_birth_date(value: str) -> date:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise PatientValidationError(
            {"birthDate": "birthDate must be a valid ISO date (YYYY-MM-DD)."}
        ) from exc


def _is_adult(birth_date: date, reference: date | None = None) -> bool:
    reference = reference or timezone.localdate()
    age = reference.year - birth_date.year
    if (reference.month, reference.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age >= 18


def validate_patient_payload(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise PatientValidationError({"detail": "Payload must be a JSON object."})

    resource_type = payload.get("resourceType")
    if resource_type != "Patient":
        raise PatientValidationError(
            {"resourceType": "resourceType must be 'Patient'."}
        )

    birth_date_raw = payload.get("birthDate")
    if not birth_date_raw:
        raise PatientValidationError({"birthDate": "birthDate is required."})

    birth_date = _parse_birth_date(birth_date_raw)
    if not _is_adult(birth_date):
        raise PatientValidationError(
            {"birthDate": "Patient must be 18 years or older."}
        )

    names = payload.get("name")
    if not names or not isinstance(names, list):
        raise PatientValidationError({"name": "At least one name entry is required."})

    return payload
