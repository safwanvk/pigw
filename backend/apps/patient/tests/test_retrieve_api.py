import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.patient.application.intake_service import create_patient
from apps.patient.infra.models import AccessLog
from apps.patient.tests.fixtures import SAMPLE_PATIENT

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user(db):
    return User.objects.create_user(username="clinician", password="pass1234")


@pytest.fixture
def patient_record(db):
    return create_patient(SAMPLE_PATIENT.copy())


@pytest.mark.django_db
def test_retrieve_requires_authentication(api_client, patient_record):
    response = api_client.get(f"/api/v1/patients/{patient_record.id}/")
    assert response.status_code == 401


@pytest.mark.django_db
def test_retrieve_masks_ssn_and_creates_audit_log(api_client, user, patient_record):
    api_client.force_authenticate(user=user)
    response = api_client.get(
        f"/api/v1/patients/{patient_record.id}/",
        REMOTE_ADDR="192.168.1.10",
    )
    assert response.status_code == 200
    assert response.data["ssn"] == "***-**-3456"
    assert "000-12-3456" not in str(response.data)

    log = AccessLog.objects.get(patient=patient_record)
    assert log.user == user
    assert log.ip_address == "192.168.1.10"


@pytest.mark.django_db
def test_retrieve_not_found(api_client, user):
    api_client.force_authenticate(user=user)
    response = api_client.get(
        "/api/v1/patients/00000000-0000-0000-0000-000000000001/"
    )
    assert response.status_code == 404
