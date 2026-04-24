from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routers.paletes import router as paletes_router
from .config import ALLOWED_ORIGINS, APP_TITLE

app = FastAPI(
    title=APP_TITLE,
    description="API para Arredondamento de Paletes",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclui o router (sem prefixo duplicado)
app.include_router(paletes_router, prefix="/api")

@app.get("/")
async def root():
    return {"message": "✅ API de Arredondamento de Paletes está rodando!"}

@app.get("/health")
async def health():
    return {"status": "healthy"}