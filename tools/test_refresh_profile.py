import tempfile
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
        ]
        expected = ["Under Review", "Merged", "Closed", "Draft", "Under Review"]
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
            self.assertEqual(first.count("\n- **["), 5)
            self.assertIn("Includes personal repositories.", first)
            self.assertIn("Intro", first)
            self.assertIn("Research", first)
            self.assertIn("Contact", first)
            for (repo, number, name, *_), label in zip(refresh.data, expected):
                self.assertIn(f"**[{name}](https://github.com/{repo}/pull/{number})**", first)
                self.assertIn(f'alt="{label}"', first)
                badge = root / "assets" / "badges" / (repo.rsplit("/", 1)[-1] + ".svg")
                self.assertIn(label, badge.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
