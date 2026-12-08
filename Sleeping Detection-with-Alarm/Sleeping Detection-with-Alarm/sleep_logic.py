"""Small, dependency-free helpers for the classroom sleep-indicator prototype."""

from dataclasses import dataclass
from math import dist

Point = tuple[float, float]
FaceDetection = tuple[Point, bool]


@dataclass
class _FaceState:
    center: Point
    last_seen: float
    closed_since: float | None = None
    alerted: bool = False


class FaceSleepTracker:
    """Track sustained eye closure per face using normalized frame positions."""

    def __init__(
        self,
        closed_seconds: float,
        match_distance: float = 0.15,
        stale_seconds: float = 1.0,
    ) -> None:
        if closed_seconds <= 0:
            raise ValueError("closed_seconds must be greater than zero")
        self._closed_seconds = closed_seconds
        self._match_distance = match_distance
        self._stale_seconds = stale_seconds
        self._faces: dict[int, _FaceState] = {}
        self._next_id = 0

    def update(self, detections: list[FaceDetection], now: float) -> list[int]:
        """Return IDs newly crossing the sustained-closure threshold."""
        self._faces = {
            face_id: state
            for face_id, state in self._faces.items()
            if now - state.last_seen <= self._stale_seconds
        }
        matched_ids: set[int] = set()
        triggered: list[int] = []

        for center, eyes_closed in detections:
            candidates = (
                (dist(center, state.center), face_id)
                for face_id, state in self._faces.items()
                if face_id not in matched_ids
            )
            distance_and_id = min(candidates, default=None)
            if (
                distance_and_id is not None
                and distance_and_id[0] <= self._match_distance
            ):
                face_id = distance_and_id[1]
                state = self._faces[face_id]
            else:
                face_id = self._next_id
                self._next_id += 1
                state = _FaceState(center=center, last_seen=now)
                self._faces[face_id] = state

            matched_ids.add(face_id)
            state.center = center
            state.last_seen = now

            if eyes_closed:
                if state.closed_since is None:
                    state.closed_since = now
                if (
                    not state.alerted
                    and now - state.closed_since >= self._closed_seconds
                ):
                    state.alerted = True
                    triggered.append(face_id)
            else:
                state.closed_since = None
                state.alerted = False

        return triggered
