from dataclasses import dataclass
from math import acos, degrees


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float
    z: float = 0.0
    visibility: float = 1.0


@dataclass(frozen=True)
class PostureIssue:
    code: str
    message: str


@dataclass(frozen=True)
class PostureResult:
    exercise_name: str
    camera_angle: str
    is_correct: bool
    confidence: float
    issues: list[PostureIssue]


def angle_between(first: Landmark, vertex: Landmark, third: Landmark) -> float:
    a = (first.x - vertex.x, first.y - vertex.y)
    b = (third.x - vertex.x, third.y - vertex.y)
    dot = a[0] * b[0] + a[1] * b[1]
    magnitude_a = (a[0] ** 2 + a[1] ** 2) ** 0.5
    magnitude_b = (b[0] ** 2 + b[1] ** 2) ** 0.5
    if magnitude_a == 0 or magnitude_b == 0:
        raise ValueError("Cannot calculate an angle from a zero-length segment")
    cosine = max(-1.0, min(1.0, dot / (magnitude_a * magnitude_b)))
    return degrees(acos(cosine))


class PostureAnalyzer:
    supported_exercises = {"squat", "biceps curl", "push-up"}
    required_visibility = 0.60

    def analyze(
        self,
        exercise_name: str,
        camera_angle: str,
        landmarks: dict[str, Landmark],
    ) -> PostureResult:
        exercise = exercise_name.strip().lower()
        angle = camera_angle.strip().lower()

        if exercise not in self.supported_exercises:
            raise ValueError("Unsupported exercise")
        if angle not in {"front", "side", "back", "three-quarter"}:
            raise ValueError("Unsupported camera angle")

        if any(
            landmark.visibility < self.required_visibility
            for landmark in landmarks.values()
        ):
            return self._low_visibility_result(exercise_name, angle)

        if exercise == "squat":
            return self._analyze_squat(exercise_name, angle, landmarks)
        if exercise == "biceps curl":
            return self._analyze_curl(exercise_name, angle, landmarks)
        return self._analyze_push_up(exercise_name, angle, landmarks)

    def _analyze_squat(
        self,
        exercise_name: str,
        camera_angle: str,
        landmarks: dict[str, Landmark],
    ) -> PostureResult:
        required = ("left_hip", "left_knee", "left_ankle", "right_hip", "right_knee", "right_ankle")
        if any(name not in landmarks for name in required):
            return self._low_visibility_result(exercise_name, camera_angle)

        left_knee = angle_between(
            landmarks["left_hip"],
            landmarks["left_knee"],
            landmarks["left_ankle"],
        )
        right_knee = angle_between(
            landmarks["right_hip"],
            landmarks["right_knee"],
            landmarks["right_ankle"],
        )

        issues: list[PostureIssue] = []
        if camera_angle not in {"side", "three-quarter"}:
            issues.append(PostureIssue(
                "camera_angle",
                "Use a side or three-quarter camera angle for squat analysis",
            ))
        if left_knee < 70 or right_knee < 70:
            issues.append(PostureIssue(
                "deep_squat",
                "Knees appear more deeply flexed than the current safety range",
            ))

        confidence = min(
            landmarks["left_knee"].visibility,
            landmarks["right_knee"].visibility,
        )
        return PostureResult(
            exercise_name,
            camera_angle,
            not issues,
            confidence,
            issues,
        )

    def _analyze_curl(
        self,
        exercise_name: str,
        camera_angle: str,
        landmarks: dict[str, Landmark],
    ) -> PostureResult:
        required = ("left_shoulder", "left_elbow", "left_wrist")
        if any(name not in landmarks for name in required):
            return self._low_visibility_result(exercise_name, camera_angle)

        elbow_angle = angle_between(
            landmarks["left_shoulder"],
            landmarks["left_elbow"],
            landmarks["left_wrist"],
        )
        issues: list[PostureIssue] = []
        if elbow_angle < 35:
            issues.append(PostureIssue(
                "curl_completion",
                "Elbow appears overly flexed at the curl endpoint",
            ))

        confidence = min(
            landmarks["left_shoulder"].visibility,
            landmarks["left_elbow"].visibility,
            landmarks["left_wrist"].visibility,
        )
        return PostureResult(
            exercise_name,
            camera_angle,
            not issues,
            confidence,
            issues,
        )

    def _analyze_push_up(
        self,
        exercise_name: str,
        camera_angle: str,
        landmarks: dict[str, Landmark],
    ) -> PostureResult:
        required = ("left_shoulder", "left_elbow", "left_wrist", "left_hip")
        if any(name not in landmarks for name in required):
            return self._low_visibility_result(exercise_name, camera_angle)

        shoulder = landmarks["left_shoulder"]
        elbow = landmarks["left_elbow"]
        wrist = landmarks["left_wrist"]
        hip = landmarks["left_hip"]

        issues: list[PostureIssue] = []
        if camera_angle not in {"side", "three-quarter"}:
            issues.append(PostureIssue(
                "camera_angle",
                "Use a side or three-quarter camera angle for push-up analysis",
            ))

        elbow_angle = angle_between(shoulder, elbow, wrist)
        if elbow_angle > 150:
            issues.append(PostureIssue(
                "elbow_lock",
                "Elbow appears locked or close to full extension",
            ))
        if abs(shoulder.y - hip.y) > 0.18:
            issues.append(PostureIssue(
                "body_alignment",
                "Shoulder and hip alignment appears uneven",
            ))

        confidence = min(
            shoulder.visibility,
            elbow.visibility,
            wrist.visibility,
            hip.visibility,
        )
        return PostureResult(
            exercise_name,
            camera_angle,
            not issues,
            confidence,
            issues,
        )

    def _low_visibility_result(
        self,
        exercise_name: str,
        camera_angle: str,
    ) -> PostureResult:
        return PostureResult(
            exercise_name,
            camera_angle,
            False,
            0.0,
            [PostureIssue(
                "missing_landmarks",
                "Required body landmarks were not detected",
            )],
        )
