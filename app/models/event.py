from datetime import datetime
from sqlalchemy import DateTime
from sqlmodel import SQLModel,Field

class EventBase(SQLModel):
    """schema base per la validazione dei dati di tipo evento"""

    title: str
    description: str
    date: datetime
    location : str

class Event(EventBase,table=True):
    """modello relazionale,classe event che rappresenta la tabella nel database"""
    id: int | None = Field(default=None, primary_key=True)
    date: datetime = Field(sa_type=DateTime)

class EventCreate(EventBase): # schema per creare un nuovo evento
    pass
class EventPublic(EventBase): # schema per restituire le info di un evento
    id: int


