from typing import Annotated
from fastapi import APIRouter, Path, HTTPException
from sqlmodel import select, delete

#from app.data.db import SessionDep
from app.models.event import Event,EventCreate,EventPublic
from app.models.user import User,UserBase
from app.models.registration import Registration

router=APIRouter(prefix="/events",tags=["events"])

@router.get("/")
def get_all_events(session: SessionDep) -> list[EventPublic]:
    """Eseguo una query che ritorna tutti gli eventi del nostro database"""
    events = session.exec(select(Event)).all()
    return events

@router.post("/", status_code=201)
def add_event(session: SessionDep, event: EventCreate) -> EventPublic:
    """event create valida automaticamente i dati del json"""
    db_event = Event.model_validate(event) #converte lo schema nel modello relazionale
    session.add(db_event)
    session.commit()
    session.refresh(db_event)
    return db_event

@router.get("/{id}")
def get_event_by_id(
    session: SessionDep,
    id: Annotated[int, Path(description="The ID of the event to get")],
) -> EventPublic:
    
    """dichiariamo il parametro di percorso id come intero"""
    event = session.get(Event, id)#cerca le righe con id PK
    if not event:#solleviamo eccezione se l'id non esiste
        raise HTTPException(status_code=404, detail="Event not found")
    return event

@router.put("/{id}")
def update_event(
    session: SessionDep,
    id: Annotated[int, Path(description="The ID of the event to update")],
    new_event: EventCreate,
) -> EventPublic:
    """aggiorniamo l'id di un evento già presente nel db"""
    event = session.get(Event, id)#recupero riga con questo id
    if not event:#se l'evento non esiste sollevo eccezione
        raise HTTPException(status_code=404, detail="Event not found")
    #aggiorno i dati dell'evento
    event.title = new_event.title
    event.description = new_event.description
    event.date = new_event.date
    event.location = new_event.location
    session.add(event)
    session.commit()
    session.refresh(event)
    return event


@router.post("/{id}/register", status_code=201)
def register_user_to_event(
    session: SessionDep,
    id: Annotated[int, Path(description="The ID of the event")],
    user_data: UserBase,
):
    """registro l'utente all'evento con id indicato,se non ce un utente lo creiamo"""
    event = session.get(Event, id)
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    #verifico se l'utente esiste se no lo creo e lo inserisco nel db
    user = session.get(User, user_data.username)
    if not user:
        user = User.model_validate(user_data)
        session.add(user)
        session.commit()

    existing_reg = session.get(Registration, (user_data.username, id))
    if existing_reg:#se è true vuoldire che l'utente è gia registrato dobbiamo uscire
        raise HTTPException(
            status_code=400, detail="User already registered to this event"
        )
    #utente non registrato all'evento lo aggiungiamo
    registration = Registration(username=user_data.username, event_id=id)
    session.add(registration)
    session.commit()
    return {"message": "User successfully registered to event"}

@router.delete("/")
def delete_all_events(session: SessionDep):
    """cancello tutti gli eventi e le registrazioni associate senza filtri"""
    session.exec(delete(Registration))
    session.exec(delete(Event))
    session.commit()
    return {"messaggio": "tutti gli eventi sono cancellati"}


@router.delete("/{id}")
def delete_event(
    session: SessionDep,
    id: Annotated[int, Path(description="The ID of the event to delete")],
):
    """cancello tutti gli eventi con un determinato id e le registrazioni a loro associati in cascata"""
    event = session.get(Event, id)#controllo eventi con determinato id
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    session.exec(delete(Registration).where(Registration.event_id == id))
    session.delete(event)
    session.commit()
    return {"messaggio": "Evento cancellato"}