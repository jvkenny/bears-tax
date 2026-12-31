"""Offline regression for the re-runnable data fetch."""
import email.message
import io
import pathlib
import runpy
import shutil
import tempfile
import unittest
import urllib.error
from unittest.mock import patch


class Response(io.BytesIO):
    def info(self):
        headers = email.message.Message()
        headers["Content-Length"] = "8"
        return headers


class FetchTest(unittest.TestCase):
    def test_interrupted_download_is_fetched_again(self):
        with tempfile.TemporaryDirectory() as work:
            script = pathlib.Path(work) / "fetch.py"
            shutil.copyfile(pathlib.Path(__file__).with_name("fetch.py"), script)
            with patch("urllib.request.urlopen", return_value=Response(b"part")):
                with self.assertRaises(urllib.error.ContentTooShortError):
                    runpy.run_path(str(script))

            with patch("urllib.request.urlopen", side_effect=lambda *args: Response(b"complete")) as fetch:
                runpy.run_path(str(script))
            self.assertEqual(fetch.call_count, 4)
            self.assertEqual((script.parent / "data/play_by_play_2022.parquet").read_bytes(), b"complete")

            with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected download")):
                runpy.run_path(str(script))
