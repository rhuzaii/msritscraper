from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.service import StudentNotFoundException


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(StudentNotFoundException)
    async def student_not_found_exception_handler(
        request: Request,
        exc: StudentNotFoundException
    ):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc)}
        )

    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"}
        )