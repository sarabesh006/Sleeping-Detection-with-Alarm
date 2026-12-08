import unittest

from sleep_logic import FaceSleepTracker


class FaceSleepTrackerTests(unittest.TestCase):
    def test_alerts_once_after_sustained_closure_and_resets_when_open(self) -> None:
        tracker = FaceSleepTracker(closed_seconds=2.0)
        closed = [((0.5, 0.5), True)]
        opened = [((0.5, 0.5), False)]

        self.assertEqual(tracker.update(closed, now=0.0), [])
        self.assertEqual(tracker.update(closed, now=0.5), [])
        self.assertEqual(tracker.update(closed, now=1.0), [])
        self.assertEqual(tracker.update(closed, now=1.5), [])
        self.assertEqual(tracker.update(closed, now=2.0), [0])
        self.assertEqual(tracker.update(closed, now=2.5), [])
        self.assertEqual(tracker.update(opened, now=3.0), [])
        self.assertEqual(tracker.update(closed, now=3.1), [])
        self.assertEqual(tracker.update(closed, now=3.6), [])
        self.assertEqual(tracker.update(closed, now=4.1), [])
        self.assertEqual(tracker.update(closed, now=4.6), [])
        self.assertEqual(tracker.update(closed, now=5.2), [0])

    def test_tracks_faces_independently(self) -> None:
        tracker = FaceSleepTracker(closed_seconds=1.0)

        self.assertEqual(
            tracker.update([((0.2, 0.5), True), ((0.8, 0.5), True)], now=0.0),
            [],
        )
        self.assertEqual(
            tracker.update([((0.2, 0.5), True), ((0.8, 0.5), True)], now=1.0),
            [0, 1],
        )


if __name__ == "__main__":
    unittest.main()
