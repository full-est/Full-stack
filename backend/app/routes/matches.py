from fastapi import APIRouter

router = APIRouter(
    tags=["matches"]
)

@router.get("/{tournament_id}")
def get_matches(tournament_id: int):
    """Получить список всех матчей турнира"""
    pass

@router.get("/details/{match_id}")
def get_match_details(match_id: int):
    """Получить детали конкретного матча"""
    pass

@router.post("/{tournament_id}/generate")
def generate_matches(tournament_id: int):
    """Сгенерировать матчи (например, жеребьёвка или следующий раунд)"""
    pass
