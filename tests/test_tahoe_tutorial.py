import json
import unittest
from pathlib import Path
from unittest.mock import patch

import gcsfs
from google.auth.credentials import AnonymousCredentials


class TestTahoeTutorial(unittest.TestCase):
    def test_public_bucket_does_not_use_application_default_credentials(self):
        notebook = Path(__file__).resolve().parents[1] / "tahoe-100M" / "tutorial-py.ipynb"
        setup = next(
            "".join(cell["source"])
            for cell in json.loads(notebook.read_text())["cells"]
            if cell["cell_type"] == "code" and "gcsfs.GCSFileSystem(" in "".join(cell["source"])
        )
        scope = {"gcsfs": gcsfs}
        with patch("google.auth.default", return_value=(AnonymousCredentials(), None)) as default:
            exec(setup, scope)
        default.assert_not_called()
        self.assertEqual(scope["fs"].credentials.method, "anon")
