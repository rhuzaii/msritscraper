from fastapi import FastAPI

from app.config import settings
from app.routes import router
from app.exceptions import register_exception_handlers


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)


app.include_router(router)

register_exception_handlers(app)


@app.get("/")
def root():
    return {"message": "Attendance Monitoring Backend Service Running"}