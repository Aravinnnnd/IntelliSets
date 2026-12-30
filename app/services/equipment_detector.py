from dataclasses import dataclass
from io import BytesIO

from PIL import Image


@dataclass(frozen=True)
class EquipmentDetection:
    name: str
    detection_class: str
    confidence: float
    message: str


class EquipmentDetector:
    """MVP image validator with a replaceable detection implementation."""

    async def detect(self, image_bytes: bytes) -> list[EquipmentDetection]:
        if not image_bytes:
            return []

        try:
            with Image.open(BytesIO(image_bytes)) as image:
                image.verify()
        except Exception:
            return []

        return []
