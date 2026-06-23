from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.patient.application.intake_service import create_patient
from apps.patient.application.validators import PatientValidationError
from apps.patient.infra.serializers.intake import PatientIntakeSerializer
from apps.patient.interfaces.auth.api_key import ApiKeyAuthentication


class PatientIntakeView(APIView):
    authentication_classes = [ApiKeyAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PatientIntakeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            record = create_patient(request.data)
        except PatientValidationError as exc:
            return Response(exc.detail, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {"id": str(record.id), "fhir_id": record.fhir_id},
            status=status.HTTP_201_CREATED,
        )
