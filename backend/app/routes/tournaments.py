from fastapi import APIRouter

router = APIRouter(
    tags=["tournaments"]
)

@router.post("/")
def create_tournament():
    """Создать новый турнир"""
    pass

@router.get("/")
def get_all_tournaments():
    """Получить список всех турниров"""
    pass

@router.get("/{tournament_id}")
def get_tournament(tournament_id: int):
    """Получить информацию о конкретном турнире"""
    pass

@router.put("/{tournament_id}")
def update_tournament(tournament_id: int):
    """Обновить данные турнира"""
    pass

@router.delete("/{tournament_id}")
def delete_tournament(tournament_id: int):
    """Удалить турнир"""
    pass

@router.post("/{tournament_id}/start")
def start_tournament(tournament_id: int):
    """Запустить турнир (генерация сетки/жеребьёвка)"""
    pass

@router.post("/{tournament_id}/finish")
def finish_tournament(tournament_id: int):
    """Завершить турнир"""
    pass
