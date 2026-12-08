import contextlib
import io
import unittest
from unittest.mock import patch

from main import _read_camera_frame


class FakeCamera:
    def __init__(self, results: list[tuple[bool, object]]) -> None:
        self._results = iter(results)

    def read(self) -> tuple[bool, object]:
        return next(self._results)


class CameraCaptureTests(unittest.TestCase):
    def test_retries_until_a_frame_is_available(self) -> None:
        frame = object()
        camera = FakeCamera([(False, None), (True, frame)])

        with contextlib.redirect_stderr(io.StringIO()), patch(
            "main.time.sleep"
        ) as sleep:
            result = _read_camera_frame(camera, 0)

        self.assertIs(result, frame)
        sleep.assert_called_once()

    def test_reports_actionable_error_after_retries(self) -> None:
        camera = FakeCamera([(False, None)] * 25)

        with contextlib.redirect_stderr(io.StringIO()), patch("main.time.sleep"):
            with self.assertRaisesRegex(
                RuntimeError, "camera privacy settings.*--camera 1"
            ):
                _read_camera_frame(camera, 0)


if __name__ == "__main__":
    unittest.main()
