# Settings para revisiones de UX: base SQLite aparte, nunca la de desarrollo ni producción.
import os
import tempfile
from pathlib import Path

from config.settings.dev import *  # noqa: F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.environ.get(
            "UX_REVIEW_DB", str(Path(tempfile.gettempdir()) / "control_gastos_ux.sqlite3")
        ),
    }
}
# El emulador entra por 10.0.2.2.
ALLOWED_HOSTS = ["*"]
