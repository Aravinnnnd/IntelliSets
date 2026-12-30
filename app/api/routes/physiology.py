from enum import Enum
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field


router = APIRouter(prefix="/physiology", tags=["physiology"])


class PhysiologicalAdaptationRequest(BaseModel):
    heart_rate_bpm: int = Field(ge=30, le=230)
    resting_heart_rate_bpm: int | None = Field(default=None, ge=30, le=230)
    hrv_ms: float | None = Field(default=None, ge=0, le=1000)
    planned_intensity: Literal["light", "moderate", "hard"] = "moderate"
    duration_minutes: int = Field(default=45, ge=5, le=240)
    fitness_level: Literal["beginner", "intermediate", "advanced"] = "beginner"


class AdaptationStatus(str, Enum):
    NORMAL = "normal"
    REDUCE = "reduce"
    STOP = "stop"


class PhysiologicalAdaptationResponse(BaseModel):
    status: AdaptationStatus
    recommended_intensity: Literal["rest", "light", "moderate", "hard"]
    intensity_multiplier: float = Field(ge=0, le=1)
    recommended_duration_minutes: int = Field(ge=5, le=240)
    rest_seconds: int = Field(ge=20, le=300)
    reasons: list[str]
    safety_notice: str


@router.post("/adapt", response_model=PhysiologicalAdaptationResponse)
async def adapt_workload(
    request: PhysiologicalAdaptationRequest,
) -> PhysiologicalAdaptationResponse:
    reasons: list[str] = []

    if request.heart_rate_bpm >= 180:
        return PhysiologicalAdaptationResponse(
            status=AdaptationStatus.STOP,
            recommended_intensity="rest",
            intensity_multiplier=0,
            recommended_duration_minutes=5,
            rest_seconds=300,
            reasons=["Heart rate is at or above 180 bpm"],
            safety_notice=(
                "Stop training and seek appropriate medical guidance if symptoms "
                "such as chest pain, faintness, or severe breathlessness occur."
            ),
        )

    resting = request.resting_heart_rate_bpm
    reserve_ratio = None
    if resting is not None:
        reserve_ratio = (request.heart_rate_bpm - resting) / max(220 - resting, 1)

    if reserve_ratio is not None and reserve_ratio >= 0.85:
        status = AdaptationStatus.STOP
        recommended_intensity: Literal["rest", "light", "moderate", "hard"] = "rest"
        intensity_multiplier = 0
        rest_seconds = 300
        reasons.append("Current heart rate indicates excessive workload reserve")
    elif reserve_ratio is not None and reserve_ratio >= 0.70:
        status = AdaptationStatus.REDUCE
        recommended_intensity = "light"
        intensity_multiplier = 0.55
        rest_seconds = 180
        reasons.append("Heart rate indicates a high exercise load")
    elif request.hrv_ms is not None and request.hrv_ms < 25:
        status = AdaptationStatus.REDUCE
        recommended_intensity = "light"
        intensity_multiplier = 0.60
        rest_seconds = 150
        reasons.append("Low heart-rate variability suggests limited recovery")
    else:
        status = AdaptationStatus.NORMAL
        intensity_by_level = {
            "beginner": {"light": 0.55, "moderate": 0.65, "hard": 0.75},
            "intermediate": {"light": 0.60, "moderate": 0.75, "hard": 0.85},
            "advanced": {"light": 0.65, "moderate": 0.80, "hard": 0.95},
        }
        intensity_multiplier = intensity_by_level[request.fitness_level][
            request.planned_intensity
        ]
        recommended_intensity = request.planned_intensity
        rest_seconds = 60 if request.planned_intensity != "hard" else 90
        reasons.append("No immediate physiological high-load indicators detected")

    if status == AdaptationStatus.NORMAL and request.heart_rate_bpm >= 150:
        status = AdaptationStatus.REDUCE
        recommended_intensity = "light"
        intensity_multiplier = 0.60
        rest_seconds = 150
        reasons.append("Heart rate is elevated above the normal adaptation range")

    duration_multiplier = intensity_multiplier
    recommended_duration = max(
        5,
        min(240, round(request.duration_minutes * duration_multiplier)),
    )

    return PhysiologicalAdaptationResponse(
        status=status,
        recommended_intensity=recommended_intensity,
        intensity_multiplier=intensity_multiplier,
        recommended_duration_minutes=recommended_duration,
        rest_seconds=rest_seconds,
        reasons=reasons,
        safety_notice=(
            "This recommendation is a fitness aid, not medical advice. Stop if "
            "you feel pain, dizziness, faintness, or unusual breathlessness."
        ),
    )
