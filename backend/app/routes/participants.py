from fastapi import APIRouter

router = APIRouter(
    tags=["participants"]
)

@router.post("/{tournament_id}/add")
def add_participant(tournament_id: int):
    """Добавить участника в турнир"""
    pass

@router.get("/{tournament_id}")
def get_participants(tournament_id: int):
    """Получить список участников турнира"""
    pass

@router.delete("/{participant_id}")
def remove_participant(participant_id: int):
    """Удалить участника из турнира"""
    pass
