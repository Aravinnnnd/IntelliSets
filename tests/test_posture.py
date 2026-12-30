from fastapi.testclient import TestClient

from app.main import app
from app.services.posture_analyzer import Landmark, PostureAnalyzer, angle_between


client = TestClient(app)


def test_angle_calculation() -> None:
    angle = angle_between(Landmark(0, 1), Landmark(0, 0), Landmark(1, 0))
    assert round(angle) == 90


def test_squat_requires_side_camera() -> None:
    landmarks = {
        "left_hip": Landmark(0.5, 0.4),
        "left_knee": Landmark(0.5, 0.7),
        "left_ankle": Landmark(0.5, 1.0),
        "right_hip": Landmark(0.6, 0.4),
        "right_knee": Landmark(0.6, 0.7),
        "right_ankle": Landmark(0.6, 1.0),
    }
    result = PostureAnalyzer().analyze("squat", "front", landmarks)
    assert result.is_correct is False
    assert result.issues[0].code == "camera_angle"


def test_push_up_detects_body_alignment_issue() -> None:
    landmarks = {
        "left_shoulder": Landmark(0.3, 0.5),
        "left_elbow": Landmark(0.5, 0.5),
        "left_wrist": Landmark(0.7, 0.5),
        "left_hip": Landmark(0.5, 0.8),
    }
    result = PostureAnalyzer().analyze("push-up", "side", landmarks)
    assert result.is_correct is False
    assert any(issue.code == "body_alignment" for issue in result.issues)


def test_posture_api_rejects_unknown_exercise() -> None:
    response = client.post(
        "/api/v1/posture/analyze",
        json={
            "exercise_name": "jumping jacks",
            "camera_angle": "front",
            "landmarks": {
                "nose": {"x": 0.5, "y": 0.2, "visibility": 0.9}
            },
        },
    )
    assert response.status_code == 422
