from fastapi import FastAPI

from app.api.router import api_router
from app.core.config import settings
from app import models as _models  # noqa: F401


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
)

app.include_router(api_router, prefix=settings.api_v1_prefix)
