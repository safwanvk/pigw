import re


def mask_ssn(ssn: str | None) -> str | None:
    if not ssn:
        return None
    digits = re.sub(r"\D", "", ssn)
    if len(digits) < 4:
        return "***-**-****"
    return f"***-**-{digits[-4:]}"


def mask_passport(passport: str | None) -> str | None:
    if not passport:
        return None
    visible = passport[-4:] if len(passport) >= 4 else passport
    return f"***{visible}"


def build_sanitized_patient(record) -> dict:
    ssn = record.ssn_encrypted
    passport = record.passport_encrypted

    return {
        "id": str(record.id),
        "fhir_id": record.fhir_id,
        "family_name": record.family_name,
        "given_names": record.given_names,
        "gender": record.gender,
        "birth_date": record.birth_date.isoformat(),
        "phone": record.phone,
        "ssn": mask_ssn(ssn),
        "passport": mask_passport(passport),
        "active": record.raw_payload.get("active"),
    }
