import tempfile
import shutil
import xml.etree.ElementTree as ET
import unittest
from pathlib import Path
from unittest.mock import patch

import refresh_profile as refresh


class MobileLayoutTest(unittest.TestCase):
    def test_refresh_preserves_mobile_layout_and_states(self):
        states = [
            {"state": "open", "draft": False},
            {"state": "closed", "merged": True},
            {"state": "closed", "merged": False},
            {"state": "open", "draft": True},
            {"state": "open", "draft": False},
            {"state": "open", "draft": False},
            {"state": "open", "draft": False},
            {"state": "open", "draft": False},
        ]
        expected = ["Open · Under Review", "Merged", "Closed", "Draft", "Open · Under Review", "Open · Under Review", "Open · Under Review", "Open · Under Review"]
        self.assertEqual(len(refresh.data), len(states))
        self.assertEqual(refresh.data[-3][:2], ("vllm-project/vllm", 78164))
        self.assertEqual(refresh.data[-2][:2], ("triton-lang/triton", 13435))
        self.assertEqual(refresh.data[-1][:2], ("microsoft/onnxruntime", 35078))
        payloads = {
            f"repos/{repo}/pulls/{number}": {
                "number": number,
                "user": {"login": "Hyeopgeon-Lee"},
                "html_url": f"https://github.com/{repo}/pull/{number}",
                **state,
            }
            for (repo, number, *_), state in zip(refresh.data, states)
        }

        def fake_api(path, *_):
            if path in payloads:
                return payloads[path]
            return {"total_count": 10, "incomplete_results": False}

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "assets" / "badges").mkdir(parents=True)
            shutil.copytree(refresh.ROOT / "assets" / "logos", root / "assets" / "logos")
            readme = root / "README.md"
            readme.write_text(
                "Intro\n<!-- OSS:START -->\nold\n<!-- OSS:END -->\n"
                "Research\n<!-- ACTIVITY:START -->\nold\n<!-- ACTIVITY:END -->\nContact\n",
                encoding="utf-8",
            )
            with patch.object(refresh, "ROOT", root), patch.object(refresh, "api", fake_api):
                refresh.main()
                first = readme.read_text(encoding="utf-8")
                refresh.main()
                self.assertEqual(first, readme.read_text(encoding="utf-8"))
            self.assertNotIn("| Project", first)
            self.assertNotIn("| Public pull requests", first)
            self.assertEqual(first.count('width="300"'), 8)
            self.assertIn("Includes personal repositories.", first)
            self.assertIn("Intro", first)
            self.assertIn("Research", first)
            self.assertIn("Contact", first)
            for (repo, number, name, *_), label in zip(refresh.data, expected):
                self.assertIn(f'href="https://github.com/{repo}/pull/{number}"', first)
                self.assertIn(f'alt="{name} #{number} — {label}:', first)
                badge = root / "assets" / "badges" / (repo.rsplit("/", 1)[-1] + ".svg")
                self.assertIn(label, badge.read_text(encoding="utf-8"))
                card = root / "assets" / "cards" / (repo.rsplit("/", 1)[-1] + ".svg")
                ET.fromstring(card.read_text(encoding="utf-8"))
                self.assertIn(label.upper(), card.read_text(encoding="utf-8"))
            stats = (root / "assets" / "cards" / "activity-stats.svg").read_text()
            ET.fromstring(stats)
            self.assertIn("Includes personal repositories", stats)
            self.assertTrue((root / "assets" / "cards" / "profile-banner.svg").is_file())


if __name__ == "__main__":
    unittest.main()
