"""Force test settings when pytest runs inside Docker (dev env overrides pytest.ini)."""
import os

os.environ["DJANGO_SETTINGS_MODULE"] = "pigw.settings.test"


def pytest_configure():
    os.environ["DJANGO_SETTINGS_MODULE"] = "pigw.settings.test"
