SSN_SYSTEM = "http://hl7.org/fhir/sid/us-ssn"
PASSPORT_SYSTEM_FRAGMENT = "passport"


def parse_identifiers(identifiers: list | None) -> dict[str, str | None]:
    ssn = None
    passport = None
    for item in identifiers or []:
        system = item.get("system", "")
        value = item.get("value")
        if not value:
            continue
        if system == SSN_SYSTEM:
            ssn = value
        elif PASSPORT_SYSTEM_FRAGMENT in system.lower():
            passport = value
    return {"ssn": ssn, "passport": passport}


def parse_name(names: list | None) -> dict:
    family_name = ""
    given_names = []
    for name in names or []:
        if name.get("use") in (None, "official", "usual"):
            family_name = name.get("family", "") or family_name
            given_names = name.get("given", []) or given_names
            if family_name or given_names:
                break
    return {"family_name": family_name, "given_names": given_names}


def parse_phone(telecom: list | None) -> str:
    for entry in telecom or []:
        if entry.get("system") == "phone" and entry.get("value"):
            return entry["value"]
    return ""
