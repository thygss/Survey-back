from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import Base, engine
import models
from auth import router as auth_router
from events import event_router  # ← Importado como event_router
from photos import router as photos_router
import os

app = FastAPI(
    title="Survey SaaS API", description="API para sistema de surveys com face matching"
)

# cria tabelas
Base.metadata.create_all(bind=engine)

# cria diretório de uploads se não existir
os.makedirs("uploads/photos", exist_ok=True)

# serve arquivos estáticos (fotos)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# inclui rotas
app.include_router(auth_router)
app.include_router(event_router)
app.include_router(photos_router)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Survey SaaS API"}
