from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.services.equipment_detector import EquipmentDetector


router = APIRouter(prefix="/equipment", tags=["equipment"])
detector = EquipmentDetector()


class EquipmentDetectionResponse(BaseModel):
    detected: list[dict[str, str | float]]
    message: str


@router.post("/detect", response_model=EquipmentDetectionResponse)
async def detect_equipment(
    image: UploadFile = File(...),
) -> EquipmentDetectionResponse:
    if image.content_type not in {"image/jpeg", "image/png", "image/webp"}:
        raise HTTPException(
            status_code=415,
            detail="Image must be JPEG, PNG, or WebP.",
        )

    image_bytes = await image.read()
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="Image exceeds the 10 MB limit.",
        )

    detections = await detector.detect(image_bytes)
    if not detections:
        return EquipmentDetectionResponse(
            detected=[],
            message="No supported equipment was detected.",
        )

    return EquipmentDetectionResponse(
        detected=[
            {
                "name": detection.name,
                "detection_class": detection.detection_class,
                "confidence": detection.confidence,
            }
            for detection in detections
        ],
        message="Equipment detection completed.",
    )
