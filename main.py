# numerical-llm/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.explanation import explain_router

app = FastAPI(title="Numerical‑LLM")
origins = [
    "http://localhost:3002",   # React
    "http://localhost:5000",   # api‑numerical
    "http://localhost:3001",   # engine‑numerical (solo para pruebas Swagger)
    "http://localhost:3003",   # este mismo servicio (cuando lo pruebas desde Swagger)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET","POST"],
    allow_headers=["*"],
)

app.include_router(explain_router, prefix="/ai")
