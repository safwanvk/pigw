from django.urls import path

from apps.patient.interfaces.views.intake import PatientIntakeView

urlpatterns = [
    path("patient-intake/", PatientIntakeView.as_view(), name="patient-intake"),
]
