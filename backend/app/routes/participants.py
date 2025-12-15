from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.routes.auth import get_current_user

router = APIRouter(prefix="/participants", tags=["Participants"])


@router.get("/", response_model=List[schemas.ParticipantOut])
def get_participants(
        db: Session = Depends(get_db),
        tournament_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
):
    query = db.query(models.Participant)

    if tournament_id:
        query = query.filter(models.Participant.tournament_id == tournament_id)

    participants = query.offset(skip).limit(limit).all()

    # Преобразуем каждого участника в словарь
    result = []
    for participant in participants:
        result.append({
            "id": participant.id,
            "user_id": participant.user_id,
            "tournament_id": participant.tournament_id,
            "status": participant.status.value if hasattr(participant.status, 'value') else participant.status,
            "rating": participant.rating,
            "seed": participant.seed,
            "joined_at": participant.joined_at
        })

    return result


@router.get("/{participant_id}", response_model=schemas.ParticipantDetailOut)
def get_participant(
        participant_id: int,
        db: Session = Depends(get_db)
):
    participant = db.query(models.Participant) \
        .options(
        joinedload(models.Participant.user),
        joinedload(models.Participant.tournament)
    ) \
        .filter(models.Participant.id == participant_id) \
        .first()

    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")

    user_dict = None
    if participant.user:
        user_dict = {
            "id": participant.user.id,
            "username": participant.user.username,
            "email": participant.user.email,
            "role": participant.user.role.value if hasattr(participant.user.role, 'value') else participant.user.role,
            "is_active": participant.user.is_active,
            "created_at": participant.user.created_at
        }

    # Преобразуем турнир
    tournament_dict = None
    if participant.tournament:
        tournament_dict = {
            "id": participant.tournament.id,
            "name": participant.tournament.name,
            "description": participant.tournament.description,
            "system": participant.tournament.system.value if hasattr(participant.tournament.system,
                                                                     'value') else participant.tournament.system,
            "max_participants": participant.tournament.max_participants,
            "start_date": participant.tournament.start_date,
            "end_date": participant.tournament.end_date,
            "is_public": participant.tournament.is_public,
            "rules": participant.tournament.rules,
            "creator_id": participant.tournament.creator_id,
            "status": participant.tournament.status.value if hasattr(participant.tournament.status,
                                                                     'value') else participant.tournament.status,
            "current_participants": participant.tournament.current_participants,
            "created_at": participant.tournament.created_at
        }

    return {
        "id": participant.id,
        "user_id": participant.user_id,
        "tournament_id": participant.tournament_id,
        "status": participant.status.value if hasattr(participant.status, 'value') else participant.status,
        "rating": participant.rating,
        "seed": participant.seed,
        "joined_at": participant.joined_at,
        "user": user_dict,
        "tournament": tournament_dict
    }


@router.post("/", response_model=schemas.ParticipantOut, status_code=status.HTTP_201_CREATED)
def register_for_tournament(
        participant_data: schemas.ParticipantCreate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    # Находим турнир
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == participant_data.tournament_id
    ).first()

    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Проверяем доступность регистрации
    if tournament.status != models.TournamentStatus.REGISTRATION:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tournament registration is closed"
        )

    # Проверяем максимальное количество участников
    if tournament.max_participants and tournament.current_participants >= tournament.max_participants:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tournament is full"
        )

    # Проверяем, не зарегистрирован ли уже
    existing = db.query(models.Participant).filter(
        models.Participant.tournament_id == participant_data.tournament_id,
        models.Participant.user_id == current_user.id
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already registered for this tournament"
        )

    # Создаем участника
    participant = models.Participant(
        user_id=current_user.id,
        tournament_id=participant_data.tournament_id,
        status=models.ParticipantStatus.PENDING
    )

    # Обновляем счетчик участников
    tournament.current_participants += 1

    db.add(participant)
    db.commit()
    db.refresh(participant)
    return {
        "id": participant.id,
        "user_id": participant.user_id,
        "tournament_id": participant.tournament_id,
        "status": participant.status.value if hasattr(participant.status, 'value') else participant.status,
        "rating": participant.rating,
        "seed": participant.seed,
        "joined_at": participant.joined_at
    }


@router.put("/{participant_id}", response_model=schemas.ParticipantOut)
def update_participant(
        participant_id: int,
        participant_update: schemas.ParticipantUpdate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    participant = db.query(models.Participant).filter(
        models.Participant.id == participant_id
    ).first()

    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")

    # Проверяем права
    tournament = participant.tournament
    is_owner = participant.user_id == current_user.id
    is_referee = current_user in tournament.referees

    if not (is_owner or is_referee):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this participant"
        )

    # Только рефери может менять статус и seed
    if not is_referee and (participant_update.status or participant_update.seed):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only referees can update status and seed"
        )

    # Обновляем
    update_data = participant_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(participant, field, value)

    db.commit()
    db.refresh(participant)
    return {
        "id": participant.id,
        "user_id": participant.user_id,
        "tournament_id": participant.tournament_id,
        "status": participant.status.value if hasattr(participant.status, 'value') else participant.status,
        "rating": participant.rating,
        "seed": participant.seed,
        "joined_at": participant.joined_at
    }


@router.delete("/{participant_id}", status_code=status.HTTP_204_NO_CONTENT)
def leave_tournament(
        participant_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    participant = db.query(models.Participant).filter(
        models.Participant.id == participant_id
    ).first()

    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")

    # Проверяем права
    is_owner = participant.user_id == current_user.id
    tournament = participant.tournament
    is_referee = current_user in tournament.referees

    if not (is_owner or is_referee):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to remove this participant"
        )

    # Обновляем счетчик
    tournament.current_participants -= 1

    db.delete(participant)
    db.commit()
    return None


@router.post("/{participant_id}/confirm", response_model=schemas.ParticipantOut)
def confirm_participant(
        participant_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    # Только для рефери
    if current_user.role != models.UserRole.REFEREE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only referees can confirm participants"
        )

    participant = db.query(models.Participant) \
        .join(models.Tournament) \
        .filter(models.Participant.id == participant_id) \
        .first()

    if not participant:
        raise HTTPException(status_code=404, detail="Participant not found")

    # Проверяем, что текущий пользователь - рефери этого турнира
    tournament = participant.tournament
    if current_user not in tournament.referees:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a referee for this tournament"
        )

    # Подтверждаем
    participant.status = models.ParticipantStatus.CONFIRMED
    db.commit()
    db.refresh(participant)

    return {
        "id": participant.id,
        "user_id": participant.user_id,
        "tournament_id": participant.tournament_id,
        "status": participant.status.value if hasattr(participant.status, 'value') else participant.status,
        "rating": participant.rating,
        "seed": participant.seed,
        "joined_at": participant.joined_at
    }
