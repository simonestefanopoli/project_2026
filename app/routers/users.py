from fastapi import APIRouter, HTTPException
from sqlmodel import select
from app.data.db import SessionDep
from app.models.user import User, UserBase
from app.models.registration import Registration

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def get_users(session: SessionDep) -> list[User]:
    """Restituisce la lista di tutti gli utenti presenti nel database."""
    return list(session.exec(select(User)).all())


@router.post("")
def create_user(user_data: UserBase, session: SessionDep) -> User:
    """Crea un nuovo utente nel database se lo username non è già in uso."""
    existing_user = session.get(User, user_data.username)
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    new_user = User.model_validate(user_data)
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return new_user


@router.get("/{username}")
def get_user(username: str, session: SessionDep) -> User:
    """Restituisce i dettagli di un singolo utente cercandolo per username."""
    user = session.get(User, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.delete("/{username}")
def delete_user(username: str, session: SessionDep):
    """Elimina un utente e tutte le sue registrazioni agli eventi (cascade)."""
    user = session.get(User, username)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    registrations = session.exec(
        select(Registration).where(Registration.username == username)
    ).all()
    for reg in registrations:
        session.delete(reg)

    session.delete(user)
    session.commit()
    return {"message": f"User {username} deleted successfully"}


@router.delete("")
def delete_all_users(session: SessionDep):
    """Elimina tutte le registrazioni e tutti gli utenti dal database."""
    registrations = session.exec(select(Registration)).all()
    for reg in registrations:
        session.delete(reg)

    users = session.exec(select(User)).all()
    for user in users:
        session.delete(user)

    session.commit()
    return {"message": "All users deleted successfully"}