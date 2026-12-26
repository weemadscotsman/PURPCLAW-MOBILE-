import tempfile
import unittest
from pathlib import Path

from android_preflight import select_variant, source_problems, version_description


class AndroidPreflightTests(unittest.TestCase):
    def test_detects_markdown_in_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "app/src/main/java/com/example"
            source.mkdir(parents=True)
            (source / "WorkSessionService.kt").write_text(
                "\ufeff\n# WorkSession Persistence + Background Execution + Notifications\n",
                encoding="utf-8",
            )
            (source / "Valid.kt").write_text(
                "// Real Kotlin\npackage com.example\nclass Valid\n", encoding="utf-8"
            )
            (source / "Valid.java").write_text(
                "/* comment */\npackage com.example;\nclass Valid {}\n", encoding="utf-8"
            )
            problems = source_problems(root)
            self.assertEqual(1, len(problems))
            self.assertIn("WorkSessionService.kt: starts with Markdown", problems[0])

    def test_empty_snapshot_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn("no .kt or .java", source_problems(Path(tmp))[0])

    def test_versions_kotlin_and_groovy(self):
        for name, body in (
            ("build.gradle.kts", 'versionCode = 91\nversionName = "1.0.91"\n'),
            ("build.gradle", 'versionCode 91\nversionName "1.0.91"\n'),
        ):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "app").mkdir()
                (root / "app" / name).write_text(body, encoding="utf-8")
                self.assertIn("versionCode=91, versionName=1.0.91", version_description(root))

    def test_selects_public_tester_over_debug(self):
        self.assertEqual(
            "PublicTester",
            select_variant("assembleDebug - Debug APK\ntestDebugUnitTest - Run tests\n"
                           "assemblePublicTester - Preview APK\ntestPublicTesterUnitTest - Run tests"),
        )

    def test_selects_public_tester_flavor(self):
        self.assertEqual(
            "PublicTesterDebug",
            select_variant("assemblePublicTesterDebug\ntestPublicTesterDebugUnitTest"),
        )

    def test_selects_debug(self):
        self.assertEqual("Debug", select_variant("assembleDebug\ntestDebugUnitTest"))

    def test_refuses_unmatched_test_task(self):
        with self.assertRaisesRegex(ValueError, "testPublicTesterUnitTest"):
            select_variant("assemblePublicTester\ntestDebugUnitTest\nassembleDebug")

    def test_refuses_release_only(self):
        with self.assertRaises(ValueError):
            select_variant("assembleRelease\ntestReleaseUnitTest")


if __name__ == "__main__":
    unittest.main()
