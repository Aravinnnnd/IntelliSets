from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.posture_analyzer import Landmark, PostureAnalyzer


router = APIRouter(prefix="/posture", tags=["posture"])
analyzer = PostureAnalyzer()


class LandmarkPayload(BaseModel):
    x: float = Field(ge=0, le=1)
    y: float = Field(ge=0, le=1)
    z: float = 0.0
    visibility: float = Field(default=1.0, ge=0, le=1)


class PostureAnalysisRequest(BaseModel):
    exercise_name: str = Field(min_length=1, max_length=120)
    camera_angle: str = Field(pattern="^(front|side|back|three-quarter)$")
    landmarks: dict[str, LandmarkPayload] = Field(min_length=1)


class PostureIssueResponse(BaseModel):
    code: str
    message: str


class PostureAnalysisResponse(BaseModel):
    exercise_name: str
    camera_angle: str
    is_correct: bool
    confidence: float = Field(ge=0, le=1)
    issues: list[PostureIssueResponse]


@router.post("/analyze", response_model=PostureAnalysisResponse)
async def analyze_posture(request: PostureAnalysisRequest) -> PostureAnalysisResponse:
    landmarks = {
        name: Landmark(
            x=landmark.x,
            y=landmark.y,
            z=landmark.z,
            visibility=landmark.visibility,
        )
        for name, landmark in request.landmarks.items()
    }

    try:
        result = analyzer.analyze(
            exercise_name=request.exercise_name,
            camera_angle=request.camera_angle,
            landmarks=landmarks,
        )
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return PostureAnalysisResponse(
        exercise_name=result.exercise_name,
        camera_angle=result.camera_angle,
        is_correct=result.is_correct,
        confidence=result.confidence,
        issues=[
            PostureIssueResponse(code=issue.code, message=issue.message)
            for issue in result.issues
        ],
    )
