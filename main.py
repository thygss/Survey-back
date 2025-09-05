from fastapi import FastAPI
from database import Base, engine
import models
from auth import router as auth_router

app = FastAPI()

# cria tabelas
Base.metadata.create_all(bind=engine)

# inclui rotas
app.include_router(auth_router)


@app.get("/")
def read_root():
    return {"message": "Welcome to the Survey SaaS API"}
