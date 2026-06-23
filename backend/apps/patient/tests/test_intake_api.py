import pytest
from rest_framework.test import APIClient

from apps.patient.infra.models import PatientRecord
from apps.patient.tests.fixtures import SAMPLE_PATIENT


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_intake_requires_api_key(api_client):
    response = api_client.post("/api/v1/patient-intake/", SAMPLE_PATIENT, format="json")
    assert response.status_code == 403


@pytest.mark.django_db
def test_intake_success_with_api_key(api_client):
    response = api_client.post(
        "/api/v1/patient-intake/",
        SAMPLE_PATIENT,
        format="json",
        HTTP_X_API_KEY="test-intake-key",
    )
    assert response.status_code == 201
    assert "id" in response.data
    assert response.data["fhir_id"] == "example-123"
    assert PatientRecord.objects.count() == 1


@pytest.mark.django_db
def test_intake_invalid_api_key(api_client):
    response = api_client.post(
        "/api/v1/patient-intake/",
        SAMPLE_PATIENT,
        format="json",
        HTTP_X_API_KEY="wrong-key",
    )
    assert response.status_code == 403


@pytest.mark.django_db
def test_intake_rejects_under_eighteen(api_client):
    payload = {**SAMPLE_PATIENT, "birthDate": "2010-01-01"}
    response = api_client.post(
        "/api/v1/patient-intake/",
        payload,
        format="json",
        HTTP_X_API_KEY="test-intake-key",
    )
    assert response.status_code == 400
    assert "birthDate" in response.data
    assert PatientRecord.objects.count() == 0


@pytest.mark.django_db
def test_intake_rejects_invalid_resource_type(api_client):
    payload = {**SAMPLE_PATIENT, "resourceType": "Observation"}
    response = api_client.post(
        "/api/v1/patient-intake/",
        payload,
        format="json",
        HTTP_X_API_KEY="test-intake-key",
    )
    assert response.status_code == 400
    assert "resourceType" in response.data
    assert PatientRecord.objects.count() == 0
