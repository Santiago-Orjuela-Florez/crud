from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from Backend.src.routers import api_router
from Backend.src.services import (
    BusinessRuleException,
    ConflictException,
    NotFoundException,
)

app = FastAPI(title="API CRUD Cursos y Matrículas", version="1.0.0")


@app.exception_handler(NotFoundException)
async def not_found_exception_handler(
    request: Request, exc: NotFoundException
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


@app.exception_handler(ConflictException)
async def conflict_exception_handler(
    request: Request, exc: ConflictException
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": str(exc)},
    )


@app.exception_handler(BusinessRuleException)
async def business_rule_exception_handler(
    request: Request, exc: BusinessRuleException
) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": str(exc)},
    )


app.include_router(api_router)


@app.get("/", tags=["Health"])
async def root() -> dict[str, str]:
    return {"status": "ok"}
