from fastapi import APIRouter

router = APIRouter(
    tags=["auth"]
)

@router.post("/register")
def register_user():
    """Регистрация нового пользователя"""
    pass

@router.post("/login")
def login_user():
    """Авторизация пользователя"""
    pass

@router.get("/me")
def get_current_user():
    """Получить информацию о текущем пользователе"""
    pass