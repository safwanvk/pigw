SAMPLE_PATIENT = {
    "resourceType": "Patient",
    "id": "example-123",
    "active": True,
    "name": [
        {
            "use": "official",
            "family": "Chalmers",
            "given": ["Peter", "James"],
        }
    ],
    "gender": "male",
    "birthDate": "1980-12-25",
    "identifier": [
        {
            "system": "http://hl7.org/fhir/sid/us-ssn",
            "value": "000-12-3456",
        }
    ],
    "telecom": [
        {
            "system": "phone",
            "value": "(555) 555-5555",
            "use": "home",
        }
    ],
}
