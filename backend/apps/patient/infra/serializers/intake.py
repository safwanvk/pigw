from rest_framework import serializers


class PatientIntakeSerializer(serializers.Serializer):
    resourceType = serializers.CharField()
    id = serializers.CharField(required=False, allow_blank=True)
    active = serializers.BooleanField(required=False)
    name = serializers.ListField(child=serializers.DictField(), required=False)
    gender = serializers.CharField(required=False, allow_blank=True)
    birthDate = serializers.CharField()
    identifier = serializers.ListField(child=serializers.DictField(), required=False)
    telecom = serializers.ListField(child=serializers.DictField(), required=False)

    def to_internal_value(self, data):
        if not isinstance(data, dict):
            raise serializers.ValidationError("Payload must be a JSON object.")
        return data
