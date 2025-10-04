# events.py
from fastapi import APIRouter

# Esta linha é ESSENCIAL - define o router
event_router = APIRouter()


@event_router.get("/events")
def get_events():
    return {"message": "Events endpoint"}


# Adicione outras rotas conforme necessário
@event_router.post("/events")
def create_event():
    return {"message": "Event created"}
