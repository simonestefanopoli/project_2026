from typing import Annotated
from fastapi import APIRouter, Path, HTTPException
from sqlmodel import select, delete

#from app.data.db import SessionDep
from app.models.event import Event,EventCreate,EventPublic
from app.models.user import User,UserBase
from app.models.registration import Registration

router=APIRouter(prefix="/events",tags=["events"])

