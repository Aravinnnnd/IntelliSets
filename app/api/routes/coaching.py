from fastapi import APIRouter, HTTPException

from app.schemas.coaching import CoachingContext, CoachingResponse
from app.services.coaching import CoachingOrchestrator


router = APIRouter(prefix="/coaching", tags=["coaching"])
orchestrator = CoachingOrchestrator()


@router.post("/generate", response_model=CoachingResponse)
async def generate_coaching(
    context: CoachingContext,
) -> CoachingResponse:
    response = orchestrator.generate(context)
    if not orchestrator.validate(response):
        raise HTTPException(
            status_code=500,
            detail="Generated coaching plan failed safety validation.",
        )
    return response
