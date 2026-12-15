"""Load the booking core from the companion checkout, using a single database."""
import os
import sys
from pathlib import Path


def configure():
    default_checkout = Path(__file__).resolve().parent.parent / "bookhobe-backend"
    root = Path(os.environ.get("BOOKHOBE_CORE", default_checkout)).resolve()
    if not (root / "bookhobe" / "settings.py").is_file():
        raise RuntimeError("Check out bookhobe-backend beside this repo, or set BOOKHOBE_CORE.")
    sys.path.insert(0, str(root))
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "business_settings")
