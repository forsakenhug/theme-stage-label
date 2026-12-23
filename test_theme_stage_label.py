import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from theme_stage_label import staging_copy

DIRECT = b"/*\nTheme Name: Example Theme - v1.8.5\nVersion: 1.8.5\n*/\nbody { margin: 0 }\n"
EXPECTED = DIRECT.replace(b"Example Theme - v1.8.5", b"Example Theme [staging]", 1)


class TransformTests(unittest.TestCase):
    def test_reported_release_suffix(self):
        self.assertEqual(staging_copy(DIRECT), EXPECTED)

    def test_preserves_bom_crlf_and_unrelated_bytes(self):
        before = b"\xef\xbb\xbf" + DIRECT.replace(b"Theme Name:", b" * Theme Name:\t").replace(b"\n", b"\r\n")
        self.assertEqual(staging_copy(before), before.replace(b"Example Theme - v1.8.5", b"Example Theme [staging]", 1))

    def test_does_not_guess_unmatched_suffix(self):
        before = DIRECT.replace(b"v1.8.5", b"v1.2.3")
        self.assertIn(b"Example Theme - v1.2.3 [staging]", staging_copy(before))

    def test_no_version_and_idempotent(self):
        before = b"/*\nTheme Name: Example\n*/\n"
        result = staging_copy(before)
        self.assertIn(b"Example [staging]", result)
        self.assertEqual(staging_copy(result), result)

    def test_leaves_later_css_and_comments_alone(self):
        later = b"/*\nTheme Name: Example Theme - v1.8.5\n*/"
        self.assertEqual(staging_copy(DIRECT + later), EXPECTED + later)

    def test_rejects_missing_empty_duplicate_or_late_header(self):
        for data in (b"body{}\n" + DIRECT, b"/*\nTheme Name: \n*/",
                     DIRECT.replace(b"Version:", b"Theme Name: Another\nVersion:"),
                     b" " * 8192 + DIRECT):
            with self.subTest(data=data[:32]), self.assertRaises(ValueError):
                staging_copy(data)

    def test_cli_writes_new_file_and_preserves_inputs_on_retries(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as root:
            source, output = Path(root) / "style.css", Path(root) / "copy.css"
            source.write_bytes(DIRECT)
            cli = [sys.executable, str(Path(__file__).with_name("theme_stage_label.py")), str(source)]
            self.assertEqual(subprocess.run([*cli, str(output)], capture_output=True).returncode, 0)
            self.assertEqual(output.read_bytes(), EXPECTED)
            for existing in (output, source):
                self.assertEqual(subprocess.run([*cli, str(existing)], capture_output=True).returncode, 1)
            self.assertEqual(output.read_bytes(), EXPECTED)
            self.assertEqual(source.read_bytes(), DIRECT)


if __name__ == "__main__":
    unittest.main()
