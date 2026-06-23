from django.urls import path

from apps.patient.interfaces.views.intake import PatientIntakeView
from apps.patient.interfaces.views.retrieve import PatientRetrieveView

urlpatterns = [
      path("patient-intake/", PatientIntakeView.as_view(), name="patient-intake"),
      path(
            "patients/<uuid:patient_id>/",
            PatientRetrieveView.as_view(),
            name="patient-retrieve",
      ),
]
