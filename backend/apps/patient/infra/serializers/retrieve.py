from rest_framework import serializers


class PatientRetrieveSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    fhir_id = serializers.CharField()
    family_name = serializers.CharField()
    given_names = serializers.ListField(child=serializers.CharField())
    gender = serializers.CharField()
    birth_date = serializers.CharField()
    phone = serializers.CharField()
    ssn = serializers.CharField(allow_null=True)
    passport = serializers.CharField(allow_null=True)
    active = serializers.BooleanField(allow_null=True)
