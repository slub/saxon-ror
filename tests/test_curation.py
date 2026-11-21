import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import update_curation as UC


class SeedPruneTests(unittest.TestCase):
    def setUp(self):
        patches = [
            mock.patch.object(UC, "_suffixes", return_value=["aaa", "bbb"]),
            mock.patch.object(UC, "_search", return_value={"items": []}),
            mock.patch.object(UC, "_search_mode", return_value=(False, 0)),
            mock.patch.object(UC.time, "sleep"),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.existing = {"aaa": [2, 1], "bbb": [3], "gone": [4]}

    def seed(self, only):
        out = io.StringIO()
        with redirect_stdout(out):
            result = UC.seed(self.existing, only=only)
        return result, out.getvalue()

    def test_full_run_drops_records_that_left(self):
        result, log = self.seed(None)
        self.assertEqual(result, {"aaa": [2, 1], "bbb": [3]})
        self.assertIn("dropped (no longer in records.json): gone", log)

    def test_narrowed_run_drops_them_too(self):
        result, _ = self.seed(["aaa"])
        self.assertEqual(result, {"aaa": [2, 1], "bbb": [3]})

    def test_empty_selection_drops_without_searching(self):
        result, _ = self.seed([])
        self.assertEqual(result, {"aaa": [2, 1], "bbb": [3]})
        UC._search.assert_not_called()

    def test_nothing_dropped_is_not_logged(self):
        del self.existing["gone"]
        result, log = self.seed(None)
        self.assertEqual(result, self.existing)
        self.assertNotIn("dropped", log)


if __name__ == "__main__":
    unittest.main()
