from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from backend.app.database import get_db
from backend.app.models import Match, Tournament, Participant, User
from backend.app.schemas import MatchStatus, MatchOut, MatchDetailOut, MatchCreate, MatchUpdate, ResultSubmit
from backend.app.routes.auth import get_current_user, get_current_referee

router = APIRouter(prefix="/matches", tags=["Matches"])


@router.get("/", response_model=List[MatchOut])
def get_matches(
        db: Session = Depends(get_db),
        tournament_id: Optional[int] = None,
        status: Optional[MatchStatus] = None,
        skip: int = 0,
        limit: int = 100
):
    query = db.query(Match)

    if tournament_id:
        query = query.filter(Match.tournament_id == tournament_id)
    if status:
        query = query.filter(Match.status == status)

    return query.offset(skip).limit(limit).all()


@router.get("/{match_id}", response_model=MatchDetailOut)
def get_match(
        match_id: int,
        db: Session = Depends(get_db)
):
    match = db.query(Match) \
        .options(
        joinedload(Match.tournament),
        joinedload(Match.participant1).joinedload(Participant.user),
        joinedload(Match.participant2).joinedload(Participant.user),
        joinedload(Match.winner).joinedload(Participant.user)
    ) \
        .filter(Match.id == match_id) \
        .first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    return match


@router.post("/", response_model=MatchOut, status_code=status.HTTP_201_CREATED)
def create_match(
        match_data: MatchCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_referee)
):
    # Находим турнир
    tournament = db.query(Tournament).filter(
        Tournament.id == match_data.tournament_id
    ).first()

    if not tournament:
        raise HTTPException(status_code=404, detail="Tournament not found")

    # Проверяем права (рефери этого турнира)
    if current_user not in tournament.referees:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a referee for this tournament"
        )

    # Создаем матч
    match = Match(**match_data.dict())

    db.add(match)
    db.commit()
    db.refresh(match)
    return match


@router.put("/{match_id}", response_model=MatchOut)
def update_match(
        match_id: int,
        match_update: MatchUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # Проверяем права
    tournament = match.tournament
    is_referee = current_user in tournament.referees

    if not is_referee:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only referees can update matches"
        )

    # Обновляем
    update_data = match_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(match, field, value)

    db.commit()
    db.refresh(match)
    return match


@router.delete("/{match_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_match(
        match_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_referee)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # Проверяем права
    tournament = match.tournament
    if current_user not in tournament.referees:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a referee for this tournament"
        )

    db.delete(match)
    db.commit()
    return None


@router.post("/{match_id}/submit-result", response_model=MatchOut)
def submit_result(
        match_id: int,
        result: ResultSubmit,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # Проверяем права
    tournament = match.tournament
    is_referee = current_user in tournament.referees

    if not is_referee:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only referees can submit results"
        )

    # Проверяем, что матч еще не завершен
    if match.status == MatchStatus.FINISHED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match is already finished"
        )

    # Проверяем, что участники назначены
    if not match.participant1_id or not match.participant2_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match participants are not set"
        )

    # Обновляем результаты
    match.score1 = result.score1
    match.score2 = result.score2
    match.status = MatchStatus.FINISHED
    match.end_time = datetime.utcnow()

    # Определяем победителя
    if result.score1 > result.score2:
        match.winner_id = match.participant1_id
    elif result.score2 > result.score1:
        match.winner_id = match.participant2_id
    else:
        # Ничья - зависит от системы турнира
        # Для single elimination ничья невозможна
        match.winner_id = None
        # TODO: Обработка ничьих для других систем

    # Логика продвижения победителя в следующий матч
    if match.winner_id and match.next_match_id:
        next_match = db.query(Match).filter(
            Match.id == match.next_match_id
        ).first()

        if next_match:
            # Определяем позицию в следующем матче
            if match.next_match_position == 1:
                next_match.participant1_id = match.winner_id
            elif match.next_match_position == 2:
                next_match.participant2_id = match.winner_id

            # Если оба участника определены, меняем статус
            if next_match.participant1_id and next_match.participant2_id:
                next_match.status = MatchStatus.SCHEDULED

    db.commit()
    db.refresh(match)
    return match


@router.post("/{match_id}/start", response_model=MatchOut)
def start_match(
        match_id: int,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):
    match = db.query(Match).filter(
        Match.id == match_id
    ).first()

    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # Проверяем права
    tournament = match.tournament
    is_referee = current_user in tournament.referees

    if not is_referee:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only referees can start matches"
        )

    # Проверяем статус
    if match.status != MatchStatus.SCHEDULED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Match is not scheduled"
        )

    # Начинаем матч
    match.status = MatchStatus.LIVE
    match.start_time = datetime.datetime.utcnow()

    db.commit()
    db.refresh(match)
    return match


@router.get("/tournament/{tournament_id}/bracket", response_model=List[MatchOut])
def get_tournament_bracket(
        tournament_id: int,
        db: Session = Depends(get_db)
):
    matches = db.query(Match) \
        .filter(Match.tournament_id == tournament_id) \
        .order_by(Match.round, Match.match_number) \
        .all()

    return matches