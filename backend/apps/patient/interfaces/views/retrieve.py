from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.patient.application.audit_service import log_access
from apps.patient.application.sanitizer import build_sanitized_patient
from apps.patient.infra.models import PatientRecord
from apps.patient.infra.serializers.retrieve import PatientRetrieveSerializer


def get_client_ip(request) -> str:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "127.0.0.1")


class PatientRetrieveView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, patient_id):
        try:
            record = PatientRecord.objects.get(pk=patient_id)
        except PatientRecord.DoesNotExist:
            return Response(
                {"detail": "Patient not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        log_access(record, request.user, get_client_ip(request))
        data = build_sanitized_patient(record)
        serializer = PatientRetrieveSerializer(data)
        return Response(serializer.data)
