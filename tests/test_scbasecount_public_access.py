import json
import unittest
from pathlib import Path
from unittest.mock import patch

import gcsfs
from google.auth.credentials import AnonymousCredentials


class TestScBaseCountPublicAccess(unittest.TestCase):
    def test_public_bucket_skips_application_default_credentials(self):
        notebook = Path(__file__).resolve().parents[1] / "scBaseCount" / "tutorial-py.ipynb"
        cells = json.loads(notebook.read_text(encoding="utf-8"))["cells"]
        setup = next(
            source
            for cell in cells
            if cell["cell_type"] == "code"
            and "gcsfs.GCSFileSystem(" in (source := "".join(cell["source"]))
        )

        scope = {"gcsfs": gcsfs}
        with patch("google.auth.default", return_value=(AnonymousCredentials(), None)) as default:
            exec(setup, scope)

        default.assert_not_called()
        self.assertEqual(scope["fs"].credentials.method, "anon")
