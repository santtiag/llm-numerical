# numerical-llm/routers/explanation.py
from fastapi import APIRouter, HTTPException, Body
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from models.const import URL_ENG
import httpx
from services.ollama import explain_interpolation
from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List

explain_router = APIRouter()


class InterpRequest(BaseModel):
    x: List[float] = Field(..., min_length=2)   # al menos dos puntos
    y: List[float] = Field(..., min_length=2)

    @field_validator('y')
    @classmethod
    def same_len(cls, v, info):
        if info.data and "x" in info.data and len(v) != len(info.data["x"]):
            raise ValueError("x and y must have the same length")
        return v


def _engine_post(path: str, payload: dict) -> dict:
    """POST a engine‑numerical (el puerto está en URL_ENG.base)."""
    r = httpx.post(f"{URL_ENG.base}{path}", json=payload, timeout=30.0)
    if r.status_code != 200:
        raise HTTPException(status_code=r.status_code, detail=r.text)
    return r.json()


@explain_router.post(
    "/interpolation/linear",
    tags=["LLM – Interpolation"],
    summary="Explicación paso a paso de la interpolación lineal usando qwen3:0.6b (thinking mode)",
)
async def explain_linear(req: InterpRequest = Body(...)):
    """
    Recibe:
    {
        "x": [1,2,3],
        "y": [5,6,7]
    }
    """
    # 1️⃣  Calculamos con engine‑numerical
    engine_res = _engine_post(URL_ENG.home.inter.lin_seg, req.dict())

    # 2️⃣  Pedimos a Ollama la explicación
    explanation = explain_interpolation(req.x, req.y, engine_res.get("Answer", {}))

    # 3️⃣  Devolvemos al cliente
    return JSONResponse(
        content=jsonable_encoder({"explanation": explanation, "raw": engine_res}),
        status_code=200,
    )
