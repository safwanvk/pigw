import pytest

from apps.patient.application.validators import PatientValidationError, validate_patient_payload
from apps.patient.tests.fixtures import SAMPLE_PATIENT


def test_valid_patient_payload():
    result = validate_patient_payload(SAMPLE_PATIENT.copy())
    assert result["resourceType"] == "Patient"


def test_invalid_resource_type():
    payload = SAMPLE_PATIENT.copy()
    payload["resourceType"] = "Observation"
    with pytest.raises(PatientValidationError) as exc:
        validate_patient_payload(payload)
    assert "resourceType" in exc.value.detail


def test_under_eighteen_rejected():
    payload = SAMPLE_PATIENT.copy()
    payload["birthDate"] = "2010-01-01"
    with pytest.raises(PatientValidationError) as exc:
        validate_patient_payload(payload)
    assert "18" in exc.value.detail["birthDate"]


def test_missing_birth_date():
    payload = SAMPLE_PATIENT.copy()
    del payload["birthDate"]
    with pytest.raises(PatientValidationError) as exc:
        validate_patient_payload(payload)
    assert "birthDate" in exc.value.detail
