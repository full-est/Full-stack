from fastapi import APIRouter

router = APIRouter(
    tags=["results"]
)

@router.post("/{match_id}/submit")
def submit_result(match_id: int):
    """Судья вносит результат матча"""
    pass

@router.get("/{tournament_id}/standings")
def get_standings(tournament_id: int):
    """Получить турнирную таблицу (результаты и очки)"""
    pass
