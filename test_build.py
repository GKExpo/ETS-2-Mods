"""Synthetic checks plus optional integration tests using local game files."""

import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import build


class PatchTests(unittest.TestCase):
    def test_exact_key_preserves_comments(self):
        source = "# a: 2\n\ta: 2 # note\nother_a: 2\n"
        self.assertEqual(build.replace_value(source, "a", 100),
                         "# a: 2\n\ta: 100 # note\nother_a: 2\n")

    def test_reject_missing_or_ambiguous(self):
        for text in ("", "a: 1\na: 2", "a: 2x"):
            with self.assertRaises(ValueError):
                build.replace_value(text, "a", 42)

    def test_coach_bonus_once(self):
        result = build.coach_bonus("bus_economy_data : bus_economy.data\n{\n}")
        self.assertIn("exp_satisfaction: 16735", result)
        with self.assertRaises(ValueError):
            build.coach_bonus(result)

    def test_skill_scope(self):
        blocks = "".join(
            f"skill_percentage_increase : .skills.{skill}.revenue\n" +
            "{\n" + " percentage_increase_per_rank[]: 0.1\n" * 3 + "}\n"
            for skill in ("long_duty", "sat_decrease", "low_accel", "unrelated")
        )
        result = build.coach_skills(blocks)
        self.assertEqual(result.count("10000.0"), 9)
        self.assertEqual(result.count("0.1"), 3)

    def test_invalid_input_leaves_no_output(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            output = root / "bad.scs"
            source = root / build.ECONOMY
            source.parent.mkdir()
            source.write_text("wrong revision")
            with self.assertRaisesRegex(ValueError, "Unsupported"):
                build.build(root, "1.62", False, output)
            with self.assertRaisesRegex(ValueError, "Coaches require"):
                build.build(root, "1.61", True, output)
            self.assertFalse(output.exists())

    def check_local(self, version, coaches, variable):
        if not os.getenv(variable):
            self.skipTest(f"Set {variable} to your extracted folder")
        root = Path(os.environ[variable])
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "local.scs"
            build.build(root, version, coaches, output)
            with ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
                names = {build.ECONOMY, build.PROFILE, "manifest.sii", "description.txt"}
                if coaches:
                    names.update({build.BUS, build.SKILLS})
                    self.assertIn(b"exp_satisfaction: 16735", archive.read(build.BUS))
                    self.assertEqual(archive.read(build.SKILLS).count(b"10000.0"), 9)
                self.assertEqual(set(archive.namelist()), names)
                self.assertIn(f'"{version}.*"'.encode(), archive.read("manifest.sii"))
                self.assertEqual(archive.read(build.ECONOMY).count(b"999999"), 6)
                self.assertIn(b"money_account: 999999", archive.read(build.PROFILE))
            with self.assertRaises(FileExistsError):
                build.build(root, version, coaches, output)

    def test_trucks_161(self):
        self.check_local("1.61", False, "ETS2_161")

    def test_trucks_162(self):
        self.check_local("1.62", False, "ETS2_162")

    def test_coaches_162(self):
        self.check_local("1.62", True, "ETS2_COACHES")


if __name__ == "__main__":
    unittest.main()
