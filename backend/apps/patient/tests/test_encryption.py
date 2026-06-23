import pytest
from django.db import connection

from apps.patient.application.intake_service import create_patient
from apps.patient.infra.models import PatientRecord
from apps.patient.tests.fixtures import SAMPLE_PATIENT


@pytest.mark.django_db
def test_ssn_stored_encrypted_in_database():
    record = create_patient(SAMPLE_PATIENT.copy())
    with connection.cursor() as cursor:
        cursor.execute("SELECT ssn_encrypted FROM patient_patientrecord")
        rows = cursor.fetchall()

    assert len(rows) == 1
    raw_value = rows[0][0]
    assert raw_value is not None
    assert "000-12-3456" not in raw_value
    assert record.ssn_encrypted == "000-12-3456"


@pytest.mark.django_db
def test_round_trip_decrypt_on_model_read():
    record = create_patient(SAMPLE_PATIENT.copy())
    reloaded = PatientRecord.objects.get(pk=record.id)
    assert reloaded.ssn_encrypted == "000-12-3456"
