from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.routes.auth import get_current_user, get_current_referee

router = APIRouter(prefix="/referees", tags=["Referees"])


@router.get("/tournament/{tournament_id}", response_model=List[schemas.UserOut])
def get_tournament_referees(
        tournament_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    return tournament.referees


@router.post("/tournament/{tournament_id}/add", response_model=List[schemas.UserOut])
def add_referee_to_tournament(
        tournament_id: int,
        user_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_referee)
):
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Проверяем, что текущий пользователь - создатель турнира
    if tournament.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only tournament creator can add referees"
        )

    # Находим пользователя для добавления
    user_to_add = db.query(models.User).filter(
        models.User.id == user_id,
        models.User.role == models.UserRole.REFEREE,
        models.User.is_active == True
    ).first()

    if not user_to_add:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Referee not found or not active"
        )

    # Проверяем, не добавлен ли уже
    if user_to_add in tournament.referees:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Referee already added to this tournament"
        )

    # Добавляем рефери
    tournament.referees.append(user_to_add)
    db.commit()

    return tournament.referees


@router.delete("/tournament/{tournament_id}/remove/{user_id}", response_model=List[schemas.UserOut])
def remove_referee_from_tournament(
        tournament_id: int,
        user_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_referee)
):
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Проверяем, что текущий пользователь - создатель турнира
    if tournament.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only tournament creator can remove referees"
        )

    # Нельзя удалить самого себя или создателя
    if user_id == tournament.creator_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot remove tournament creator"
        )

    # Находим пользователя для удаления
    user_to_remove = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if not user_to_remove:
        raise HTTPException(status_code=404, detail="User not found")

    # Проверяем, является ли он рефери этого турнира
    if user_to_remove not in tournament.referees:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User is not a referee for this tournament"
        )

    # Удаляем рефери
    tournament.referees.remove(user_to_remove)
    db.commit()

    return tournament.referees


@router.get("/my-tournaments", response_model=List[schemas.TournamentOut])
def get_my_refereed_tournaments(
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    tournaments = db.query(models.Tournament).filter(
        models.Tournament.referees.any(id=current_user.id)
    ).all()

    return tournaments


@router.post("/become-referee")
def become_referee(
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    # Меняем роль пользователя на рефери
    if current_user.role == models.UserRole.REFEREE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already a referee"
        )

    current_user.role = models.UserRole.REFEREE
    db.commit()

    return {"message": "Successfully became a referee", "role": current_user.role}