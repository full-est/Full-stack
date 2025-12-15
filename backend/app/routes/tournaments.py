from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.routes.auth import get_current_user, get_current_referee

router = APIRouter(prefix="/tournaments", tags=["Tournaments"])


# Публичные эндпоинты (не требуют авторизации)
@router.get("/", response_model=List[schemas.TournamentOut])
def get_tournaments(
        db: Session = Depends(get_db),
        skip: int = 0,
        limit: int = 100,
        system: Optional[schemas.TournamentSystem] = None,
        status: Optional[schemas.TournamentStatus] = None,
        is_public: Optional[bool] = None,
        search: Optional[str] = Query(None, min_length=1)
):
    query = db.query(models.Tournament)

    if system:
        query = query.filter(models.Tournament.system == system)
    if status:
        query = query.filter(models.Tournament.status == status)
    if is_public is not None:
        query = query.filter(models.Tournament.is_public == is_public)
    if search:
        query = query.filter(models.Tournament.name.ilike(f"%{search}%"))

    tournaments = query.offset(skip).limit(limit).all()

    result = []
    for tournament in tournaments:
        result.append({
            "id": tournament.id,
            "name": tournament.name,
            "description": tournament.description,
            "system": tournament.system.value if hasattr(tournament.system, 'value') else tournament.system,
            "max_participants": tournament.max_participants,
            "start_date": tournament.start_date,
            "end_date": tournament.end_date,
            "is_public": tournament.is_public,
            "rules": tournament.rules,
            "creator_id": tournament.creator_id,
            "status": tournament.status.value if hasattr(tournament.status, 'value') else tournament.status,
            "current_participants": tournament.current_participants,
            "created_at": tournament.created_at
        })

    return result


@router.get("/{tournament_id}", response_model=schemas.TournamentDetailOut)
def get_tournament(tournament_id: int, db: Session = Depends(get_db)):
    tournament = db.query(models.Tournament) \
        .options(
        joinedload(models.Tournament.creator),
        joinedload(models.Tournament.participants).joinedload(models.Participant.user),
        joinedload(models.Tournament.referees)
    ) \
        .filter(models.Tournament.id == tournament_id) \
        .first()

    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    participants_list = []
    for participant in tournament.participants:
        participants_list.append({
            "id": participant.id,
            "user_id": participant.user_id,
            "tournament_id": participant.tournament_id,
            "status": participant.status.value if hasattr(participant.status, 'value') else participant.status,
            "rating": participant.rating,
            "seed": participant.seed,
            "joined_at": participant.joined_at,
            "user": {
                "id": participant.user.id,
                "username": participant.user.username,
                "email": participant.user.email,
                "role": participant.user.role.value if hasattr(participant.user.role,
                                                               'value') else participant.user.role,
                "is_active": participant.user.is_active,
                "created_at": participant.user.created_at
            } if participant.user else None
        })

    # Преобразуем рефери
    referees_list = []
    for referee in tournament.referees:
        referees_list.append({
            "id": referee.id,
            "username": referee.username,
            "email": referee.email,
            "role": referee.role.value if hasattr(referee.role, 'value') else referee.role,
            "is_active": referee.is_active,
            "created_at": referee.created_at
        })

    # Возвращаем полный объект
    return {
        "id": tournament.id,
        "name": tournament.name,
        "description": tournament.description,
        "system": tournament.system.value if hasattr(tournament.system, 'value') else tournament.system,
        "max_participants": tournament.max_participants,
        "start_date": tournament.start_date,
        "end_date": tournament.end_date,
        "is_public": tournament.is_public,
        "rules": tournament.rules,
        "creator_id": tournament.creator_id,
        "status": tournament.status.value if hasattr(tournament.status, 'value') else tournament.status,
        "current_participants": tournament.current_participants,
        "created_at": tournament.created_at,
        "creator": {
            "id": tournament.creator.id,
            "username": tournament.creator.username,
            "email": tournament.creator.email,
            "role": tournament.creator.role.value if hasattr(tournament.creator.role,
                                                             'value') else tournament.creator.role,
            "is_active": tournament.creator.is_active,
            "created_at": tournament.creator.created_at
        } if tournament.creator else None,
        "participants": participants_list,
        "referees": referees_list
    }


@router.post("/", response_model=schemas.TournamentOut, status_code=status.HTTP_201_CREATED)
def create_tournament(
        tournament: schemas.TournamentCreate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_referee)  # Только судьи
):
    # Проверка уникальности имени
    existing = db.query(models.Tournament).filter(
        models.Tournament.name == tournament.name
    ).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tournament with this name already exists"
        )

    # Создание турнира
    db_tournament = models.Tournament(
        **tournament.dict(),
        creator_id=current_user.id,
        status=models.TournamentStatus.PLANNED,
        current_participants=0
    )

    # Автоматически добавляем создателя как рефери
    db_tournament.referees.append(current_user)

    db.add(db_tournament)
    db.commit()
    db.refresh(db_tournament)
    return {
        "id": db_tournament.id,
        "name": db_tournament.name,
        "description": db_tournament.description,
        "system": db_tournament.system.value if hasattr(db_tournament.system, 'value') else db_tournament.system,
        "max_participants": db_tournament.max_participants,
        "start_date": db_tournament.start_date,
        "end_date": db_tournament.end_date,
        "is_public": db_tournament.is_public,
        "rules": db_tournament.rules,
        "creator_id": db_tournament.creator_id,
        "status": db_tournament.status.value if hasattr(db_tournament.status, 'value') else db_tournament.status,
        "current_participants": db_tournament.current_participants,
        "created_at": db_tournament.created_at
    }


@router.put("/{tournament_id}", response_model=schemas.TournamentOut)
def update_tournament(
        tournament_id: int,
        tournament_update: schemas.TournamentUpdate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_referee)
):
    # Находим турнир
    db_tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if not db_tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Проверяем права (только создатель или рефери турнира)
    is_creator = db_tournament.creator_id == current_user.id
    is_referee = current_user in db_tournament.referees

    if not (is_creator or is_referee):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this tournament"
        )

    # Обновляем поля
    update_data = tournament_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_tournament, field, value)

    db.commit()
    db.refresh(db_tournament)
    return {
        "id": db_tournament.id,
        "name": db_tournament.name,
        "description": db_tournament.description,
        "system": db_tournament.system.value if hasattr(db_tournament.system, 'value') else db_tournament.system,
        "max_participants": db_tournament.max_participants,
        "start_date": db_tournament.start_date,
        "end_date": db_tournament.end_date,
        "is_public": db_tournament.is_public,
        "rules": db_tournament.rules,
        "creator_id": db_tournament.creator_id,
        "status": db_tournament.status.value if hasattr(db_tournament.status, 'value') else db_tournament.status,
        "current_participants": db_tournament.current_participants,
        "created_at": db_tournament.created_at
    }


@router.delete("/{tournament_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tournament(
        tournament_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_referee)
):
    db_tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if not db_tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Только создатель может удалить
    if db_tournament.creator_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the creator can delete the tournament"
        )

    db.delete(db_tournament)
    db.commit()
    return None


@router.post("/{tournament_id}/start", response_model=schemas.TournamentOut)
def start_tournament(
        tournament_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_referee)
):
    db_tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if not db_tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Проверяем права
    is_creator = db_tournament.creator_id == current_user.id
    is_referee = current_user in db_tournament.referees

    if not (is_creator or is_referee):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to start this tournament"
        )

    # Проверяем условия для старта
    if db_tournament.status != models.TournamentStatus.REGISTRATION:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tournament must be in registration phase"
        )

    if db_tournament.current_participants < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Need at least 2 participants to start"
        )

    # Меняем статус
    db_tournament.status = models.TournamentStatus.ONGOING
    db.commit()
    db.refresh(db_tournament)

    return {
        "id": db_tournament.id,
        "name": db_tournament.name,
        "description": db_tournament.description,
        "system": db_tournament.system.value if hasattr(db_tournament.system, 'value') else db_tournament.system,
        "max_participants": db_tournament.max_participants,
        "start_date": db_tournament.start_date,
        "end_date": db_tournament.end_date,
        "is_public": db_tournament.is_public,
        "rules": db_tournament.rules,
        "creator_id": db_tournament.creator_id,
        "status": db_tournament.status.value if hasattr(db_tournament.status, 'value') else db_tournament.status,
        "current_participants": db_tournament.current_participants,
        "created_at": db_tournament.created_at
    }


@router.post("/{tournament_id}/generate-bracket", response_model=List[schemas.MatchOut])
def generate_bracket(
        tournament_id: int,
        bracket_data: schemas.BracketGenerate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_referee)
):

    # Находим турнир
    tournament = db.query(models.Tournament).filter(
        models.Tournament.id == tournament_id
    ).first()

    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Проверяем права
    is_creator = tournament.creator_id == current_user.id
    is_referee = current_user in tournament.referees

    if not (is_creator or is_referee):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to generate bracket"
        )

    # Проверяем статус
    if tournament.status != models.TournamentStatus.ONGOING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tournament must be ongoing to generate bracket"
        )

    # Проверяем, не сгенерирована ли уже сетка
    existing_matches = db.query(models.Match).filter(
        models.Match.tournament_id == tournament_id
    ).count()

    if existing_matches > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Bracket already generated for this tournament"
        )

    # Получаем участников
    participants = db.query(models.Participant).filter(
        models.Participant.tournament_id == tournament_id,
        models.Participant.status == models.ParticipantStatus.CONFIRMED
    ).all()

    if len(participants) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Need at least 2 confirmed participants"
        )

    # Генерируем сетку в зависимости от системы
    matches = []

    try:
        # Генерируем сетку в зависимости от системы
        if tournament.system == models.TournamentSystem.SINGLE_ELIMINATION:
            from backend.app.logic.single_elimination import generate_single_elimination_bracket
            matches = generate_single_elimination_bracket(tournament, participants, bracket_data.seed_type)

        elif tournament.system == models.TournamentSystem.DOUBLE_ELIMINATION:
            from backend.app.logic.double_elimination import generate_double_elimination_bracket
            matches = generate_double_elimination_bracket(tournament, participants, bracket_data.seed_type)

        elif tournament.system == models.TournamentSystem.SWISS:
            from backend.app.logic.swiss_system import SwissSystem
            swiss_system = SwissSystem(tournament)
            matches = swiss_system.generate_first_round(participants, bracket_data.seed_type)

        elif tournament.system == models.TournamentSystem.ROUND_ROBIN:
            from backend.app.logic.round_robin import generate_round_robin_with_rounds
            matches = generate_round_robin_with_rounds(tournament, participants)

        else:
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail=f"Bracket generation for {tournament.system} not implemented yet"
            )

    except ImportError as e:
        raise HTTPException(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            detail=f"Module for {tournament.system} system not found: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating bracket: {str(e)}"
        )

        # Сохраняем матчи в БД
    db_matches = []
    for match_data in matches:
        # Удаляем внутренние поля, которых нет в модели Match
        valid_fields = {k: v for k, v in match_data.items()
                        if hasattr(models.Match, k)}

        db_match = models.Match(**valid_fields)
        db.add(db_match)
        db_matches.append(db_match)

    db.commit()

    # Обновляем ID для всех матчей
    for db_match in db_matches:
        db.refresh(db_match)

    # Преобразуем матчи в словари
    result = []
    for match in db_matches:
        result.append({
            "id": match.id,
            "tournament_id": match.tournament_id,
            "round": match.round,
            "match_number": match.match_number,
            "bracket": match.bracket,
            "participant1_id": match.participant1_id,
            "participant2_id": match.participant2_id,
            "score1": match.score1,
            "score2": match.score2,
            "winner_id": match.winner_id,
            "status": match.status.value if hasattr(match.status, 'value') else match.status,
            "next_match_id": match.next_match_id,
            "next_match_position": match.next_match_position,
            "start_time": match.start_time,
            "end_time": match.end_time,
            "notes": match.notes
        })

    return result