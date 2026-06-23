import secrets

from django.conf import settings
from rest_framework import authentication, exceptions


class ApiKeyAuthentication(authentication.BaseAuthentication):
    keyword = "Api-Key"

    def authenticate(self, request):
        api_key = request.headers.get("X-API-Key")
        if not api_key:
            auth_header = request.headers.get("Authorization", "")
            if auth_header.startswith(f"{self.keyword} "):
                api_key = auth_header[len(self.keyword) + 1 :].strip()

        if not api_key:
            raise exceptions.AuthenticationFailed("API key is required.")

        configured_key = settings.API_INTAKE_KEY
        if not configured_key:
            raise exceptions.AuthenticationFailed("API intake key is not configured.")

        if not secrets.compare_digest(api_key, configured_key):
            raise exceptions.AuthenticationFailed("Invalid API key.")

        return (None, api_key)
