from fastapi import APIRouter

router = APIRouter(
    tags=["referees"]
)

@router.post("/")
def assign_referee():
    """Назначить судью на матч"""
    pass

@router.get("/")
def get_referees():
    """Получить список всех судей"""
    pass

@router.delete("/{referee_id}")
def remove_referee(referee_id: int):
    """Удалить судью"""
    pass
