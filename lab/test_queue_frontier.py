"""Warehouse reconciliation and capacity-edge tests for the reviewer replay."""
import json
import unittest

from ops import queue
from queue_frontier import PUBLIC, check_published_queue, peak_backlog, staffing_frontier


class QueueFrontier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        study = json.loads((PUBLIC / "study.json").read_text(encoding="utf-8"))
        cls.rate = study["grid"][study["presets"][1]]["M"][0] / study["q"]["mature"]

    def test_frozen_queue_unchanged(self):
        self.assertEqual(check_published_queue(self.rate, PUBLIC / "queue.csv"), 210)

    def test_baseline_and_combined_staffing_boundaries(self):
        baseline, combined = staffing_frontier(self.rate, [0, 5])
        for mode, row, count in [(0, baseline, 132), (5, combined, 338)]:
            with self.subTest(mode=mode):
                self.assertEqual(row["minimum_headcount_for_zero_daily_backlog"], count)
                self.assertGreater(peak_backlog(queue(self.rate, mode, staff=count - 1)), 0)
                self.assertEqual(peak_backlog(queue(self.rate, mode, staff=count)), 0)
        self.assertEqual(combined["at_132_peak_backlog"], 42020)
        self.assertEqual(queue(self.rate, 5, staff=337)[-1][4], 0)

    def test_staffing_cannot_prevent_closure_backlog(self):
        [closed] = staffing_frontier(self.rate, [6])
        self.assertIsNone(closed["minimum_headcount_for_zero_daily_backlog"])
        self.assertIn("receives 5053 cases", closed["constraint"])
        self.assertEqual(queue(self.rate, 6, staff=1000)[6][4], 5053)


if __name__ == "__main__":
    unittest.main()
