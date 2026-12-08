"""Webcam prototype that flags prolonged eye closure and raises alerts."""

import argparse
import importlib
import os
import platform
import queue
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

try:
    cv2 = importlib.import_module("cv2")
    mp = importlib.import_module("mediapipe")
    mp_python = importlib.import_module("mediapipe.tasks.python")
    vision = importlib.import_module("mediapipe.tasks.python.vision")
except ImportError as error:
    raise ImportError(
        "Webcam dependencies are unavailable. Install opencv-python and "
        "mediapipe in the Python environment selected by your editor."
    ) from error

from sleep_logic import FaceSleepTracker

MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/latest/face_landmarker.task"
)
CAMERA_READ_ATTEMPTS = 25
CAMERA_READ_RETRY_DELAY_SECONDS = 0.2


def _read_camera_frame(camera: Any, camera_index: int) -> Any:
    for attempt in range(CAMERA_READ_ATTEMPTS):
        success, frame = camera.read()
        if success and frame is not None:
            return frame
        if attempt == 0:
            print("Webcam frame unavailable; retrying briefly...", file=sys.stderr)
        if attempt < CAMERA_READ_ATTEMPTS - 1:
            time.sleep(CAMERA_READ_RETRY_DELAY_SECONDS)

    raise RuntimeError(
        f"Could not read frames from webcam at index {camera_index} after "
        f"{CAMERA_READ_ATTEMPTS} attempts. Check that the camera is connected, "
        "not being used by another app, and allowed in Windows camera privacy "
        "settings. If you have multiple cameras, try another index, for example "
        "`python main.py --camera 1`."
    )


class TelegramNotifier:
    def __init__(self, bot_token: str | None, chat_id: str | None) -> None:
        bot_token = bot_token.strip() if bot_token else None
        chat_id = chat_id.strip() if chat_id else None
        if bool(bot_token) != bool(chat_id):
            missing_variable = (
                "TELEGRAM_CHAT_ID" if bot_token else "TELEGRAM_BOT_TOKEN"
            )
            print(
                f"Telegram alerts are disabled because {missing_variable} is not set. "
                "Set both Telegram variables to enable alerts; continuing with the "
                "local alarm.",
                file=sys.stderr,
            )
            bot_token = None
            chat_id = None
        self._bot_token = bot_token
        self._chat_id = chat_id
        self._messages: queue.Queue[str | None] = queue.Queue(maxsize=10)
        self._worker: threading.Thread | None = None
        if self.enabled:
            self._worker = threading.Thread(target=self._send_messages, daemon=True)
            self._worker.start()

    @property
    def enabled(self) -> bool:
        return self._bot_token is not None and self._chat_id is not None

    def send(self, message: str) -> None:
        if not self.enabled:
            return
        try:
            self._messages.put_nowait(message)
        except queue.Full:
            print("Telegram alert queue is full; this alert was not sent.", file=sys.stderr)

    def close(self) -> None:
        if self._worker is not None:
            self._messages.put(None)
            self._worker.join(timeout=12)
            if self._worker.is_alive():
                print("Telegram notifier did not stop before timeout.", file=sys.stderr)

    def _send_messages(self) -> None:
        while True:
            message = self._messages.get()
            try:
                if message is None:
                    return
                payload = urllib.parse.urlencode(
                    {"chat_id": self._chat_id, "text": message}
                ).encode("utf-8")
                request = urllib.request.Request(
                    f"https://api.telegram.org/bot{self._bot_token}/sendMessage",
                    data=payload,
                )
                try:
                    with urllib.request.urlopen(request, timeout=10) as response:
                        response.read()
                except (urllib.error.URLError, TimeoutError) as error:
                    print(f"Could not send Telegram alert: {error}", file=sys.stderr)
            finally:
                self._messages.task_done()


class LocalAlarm:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._active = False

    def trigger(self) -> None:
        with self._lock:
            if self._active:
                return
            self._active = True
        threading.Thread(target=self._sound, daemon=True).start()

    def _sound(self) -> None:
        try:
            if platform.system().lower() == "windows":
                winsound = importlib.import_module("winsound")

                for _ in range(3):
                    winsound.Beep(1100, 350)
                    time.sleep(0.15)
            else:
                for _ in range(3):
                    sys.stdout.write("\a")
                    sys.stdout.flush()
                    time.sleep(0.5)
        finally:
            with self._lock:
                self._active = False


def _get_model_path() -> Path:
    cache_root = Path(
        os.environ.get("LOCALAPPDATA", str(Path.home() / ".cache"))
    )
    model_path = cache_root / "SleepingDetection" / "face_landmarker.task"
    if model_path.is_file():
        return model_path

    model_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = model_path.with_suffix(".task.download")
    print("Downloading the Face Landmarker model for local inference...")
    try:
        with urllib.request.urlopen(MODEL_URL, timeout=60) as response:
            model_data = response.read()
        if len(model_data) < 100_000:
            raise RuntimeError("Downloaded Face Landmarker model is unexpectedly small.")
        temporary_path.write_bytes(model_data)
        temporary_path.replace(model_path)
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        if temporary_path.exists():
            temporary_path.unlink()
        raise RuntimeError(f"Could not download or save the face model: {error}") from error
    return model_path


def run(
    camera_index: int,
    closed_seconds: float,
    eye_closed_threshold: float,
    max_faces: int,
) -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    notifier = TelegramNotifier(token, chat_id)
    if not notifier.enabled:
        print("Telegram is not configured; only the local alarm will be used.")

    camera = None
    try:
        model_path = _get_model_path()
        camera = cv2.VideoCapture(camera_index)
        if not camera.isOpened():
            raise RuntimeError(f"Could not open webcam at index {camera_index}.")

        tracker = FaceSleepTracker(closed_seconds=closed_seconds)
        alarm = LocalAlarm()
        options = vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(model_path)),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=max_faces,
            min_face_detection_confidence=0.5,
            min_face_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            output_face_blendshapes=True,
        )
        with vision.FaceLandmarker.create_from_options(options) as face_landmarker:
            print("Monitoring locally. Press Q in the camera window to quit.")
            timestamp_ms = 0
            while True:
                frame = _read_camera_frame(camera, camera_index)

                height, width = frame.shape[:2]
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                timestamp_ms = max(timestamp_ms + 1, int(time.monotonic() * 1000))
                image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)
                results = face_landmarker.detect_for_video(image, timestamp_ms)
                detections = []
                overlays = []

                face_blendshapes = results.face_blendshapes or []
                for index, landmarks in enumerate(results.face_landmarks):
                    blendshapes = (
                        face_blendshapes[index]
                        if index < len(face_blendshapes)
                        else []
                    )
                    blendshape_scores = {
                        category.category_name: category.score
                        for category in blendshapes
                    }
                    eyes_closed = (
                        blendshape_scores.get("eyeBlinkLeft", 0.0)
                        >= eye_closed_threshold
                        and blendshape_scores.get("eyeBlinkRight", 0.0)
                        >= eye_closed_threshold
                    )
                    xs = [landmark.x for landmark in landmarks]
                    ys = [landmark.y for landmark in landmarks]
                    center = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
                    detections.append((center, eyes_closed))
                    overlays.append(
                        (
                            int(min(xs) * width),
                            int(min(ys) * height),
                            int(max(xs) * width),
                            int(max(ys) * height),
                            eyes_closed,
                        )
                    )

                triggered = tracker.update(detections, time.monotonic())
                if triggered:
                    alarm.trigger()
                    message = (
                        "Possible drowsiness detected: sustained eye closure. "
                        "Please check in person; this prototype does not confirm sleep."
                    )
                    print(f"{message} ({len(triggered)} face(s))")
                    notifier.send(message)

                for x1, y1, x2, y2, eyes_closed in overlays:
                    color = (0, 0, 255) if eyes_closed else (0, 180, 0)
                    label = "Eyes closed" if eyes_closed else "Monitoring"
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    cv2.putText(
                        frame,
                        label,
                        (x1, max(20, y1 - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        color,
                        2,
                    )

                try:
                    cv2.imshow("Classroom drowsiness indicator - Q to quit", frame)
                    if cv2.waitKey(1) & 0xFF == ord("q"):
                        break
                except cv2.error:
                    time.sleep(0.033)
    finally:
        if camera is not None:
            camera.release()
        try:
            cv2.destroyAllWindows()
        except cv2.error:
            pass
        notifier.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Flag prolonged eye closure using a local webcam."
    )
    parser.add_argument("--camera", type=int, default=0, help="Webcam device index.")
    parser.add_argument(
        "--closed-seconds",
        type=float,
        default=3.0,
        help="Seconds of continuous eye closure before alerting.",
    )
    parser.add_argument(
        "--eye-closed-threshold",
        type=float,
        default=0.60,
        help="Blendshape score at or above which an eye is considered closed.",
    )
    parser.add_argument(
        "--max-faces", type=int, default=10, help="Maximum number of faces to track."
    )
    args = parser.parse_args()
    if args.closed_seconds <= 0:
        parser.error("--closed-seconds must be greater than zero.")
    if not 0 < args.eye_closed_threshold < 1:
        parser.error("--eye-closed-threshold must be between zero and one.")
    if args.max_faces <= 0:
        parser.error("--max-faces must be greater than zero.")
    run(
        args.camera,
        args.closed_seconds,
        args.eye_closed_threshold,
        args.max_faces,
    )


if __name__ == "__main__":
    main()
