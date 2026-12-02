from fastapi import APIRouter, HTTPException
from sqlmodel import select
from app.data.db import SessionDep
from app.models.registration import Registration
from app.models.user import User
from app.models.event import Event

router = APIRouter(prefix="/registrations", tags=["registrations"])


@router.get("")
def get_registrations(session: SessionDep) -> list[Registration]:
    """Restituisce la lista di tutte le registrazioni agli eventi presenti nel database."""
    return list(session.exec(select(Registration)).all())


@router.delete("")
def delete_registration(username: str, event_id: int, session: SessionDep):
    """Elimina una singola registrazione verificando che utente, evento e iscrizione esistano."""
    user = session.get(User, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    event = session.get(Event, event_id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")

    registration = session.get(Registration, (username, event_id))
    if not registration:
        raise HTTPException(status_code=404, detail="Registration not found")

    session.delete(registration)
    session.commit()
    return {"message": "Registration deleted successfully"}