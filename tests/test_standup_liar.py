import os, pathlib, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import standup_liar as sl

class Translate(unittest.TestCase):
    def test_fix_becomes_corporate(self):
        out = sl.translate("fix login bug")
        self.assertIn("emergent edge case", out)
        self.assertNotIn("fix", out.lower().split(" in ")[0])

    def test_conventional_prefix_stripped(self):
        self.assertNotIn("feat", sl.translate("feat(ui): add dark mode").lower())

    def test_deterministic(self):
        self.assertEqual(sl.translate("wip checkout"), sl.translate("wip checkout"))

    def test_empty_standup_still_lies(self):
        r = sl.standup([])
        self.assertIn("strategic thinking", r["yesterday"][0])

    def test_panic_means_blocker(self):
        self.assertIn("blocker", sl.standup(["hotfix prod"])["blockers"].lower())

class Decode(unittest.TestCase):
    def test_reverse(self):
        out = sl.decode("Let's circle back and leverage synergies, bandwidth permitting.")
        self.assertIn("talk about it later", out)
        self.assertIn("use benefits", out)
        self.assertNotIn("synergies", out)

class Privacy(unittest.TestCase):
    def test_no_network_code(self):
        src = pathlib.Path(sl.__file__).read_text()
        for banned in ("socket", "urllib", "requests", "http.client"):
            self.assertNotIn(banned, src)

if __name__ == "__main__":
    unittest.main()
