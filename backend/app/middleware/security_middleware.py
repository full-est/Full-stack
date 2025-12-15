import os
from dotenv import load_dotenv
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from fastapi.responses import JSONResponse
import time
import jwt
import re
from typing import Set, Tuple

load_dotenv()

try:
    from backend.app import models
    from backend.app.database import SessionLocal

    DB_CHECK_ENABLED = True
except ImportError:
    DB_CHECK_ENABLED = False

SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")  # Fallback
ALGORITHM = "HS256"


class SecurityMiddleware(BaseHTTPMiddleware):

    def __init__(self, app):
        super().__init__(app)
        # Определяем публичные пути (путь, метод)
        self.public_paths: Set[Tuple[str, str]] = {
            ("/", "GET"),
            ("/health", "GET"),
            ("/docs", "GET"),
            ("/docs/", "GET"),  # ДОБАВЛЕНО: trailing slash
            ("/redoc", "GET"),
            ("/redoc/", "GET"),  # ДОБАВЛЕНО: trailing slash
            ("/openapi.json", "GET"),
            ("/auth/login", "POST"),
            ("/auth/register", "POST"),
        }

        # Паттерны для публичных путей
        self.public_patterns = [
            r'^/tournaments(/\d+)?$',  # GET /tournaments и /tournaments/{id}
            r'^/static/.*$',  # Все статические файлы
            r'^/docs.*$',  # Все пути начинающиеся с /docs
            r'^/redoc.*$',  # Все пути начинающиеся с /redoc
            r'.*\.(css|js|png|jpg|svg|ico|json)$',  # Статические файлы по расширению
        ]

    async def dispatch(self, request: Request, call_next):
        """
        Обрабатывает каждый запрос перед тем как он достигнет эндпоинта.
        """
        start_time = time.time()
        path = str(request.url.path)
        method = request.method

        # === 1. СПЕЦИАЛЬНАЯ ОБРАБОТКА ДЛЯ ДОКУМЕНТАЦИИ И СТАТИЧЕСКИХ ФАЙЛОВ ===
        # Проверяем расширения файлов
        static_extensions = ['.css', '.js', '.png', '.jpg', '.svg', '.ico', '.json', '.html']
        if any(path.endswith(ext) for ext in static_extensions):
            response = await call_next(request)
            self.log_request(request, start_time, response.status_code, "Static")
            return response

        # === 2. ПРОВЕРКА ПУБЛИЧНЫХ ПУТЕЙ ===
        if self.is_public_path(path, method):
            # Публичный путь - пропускаем без проверки токена
            response = await call_next(request)
            self.add_security_headers(response)
            self.log_request(request, start_time, response.status_code, "Public")
            return response

        # === 3. ПРОВЕРКА JWT ДЛЯ ЗАЩИЩЕННЫХ ПУТЕЙ ===
        auth_header = request.headers.get("Authorization")

        # Проверяем наличие заголовка Authorization
        if not auth_header or not auth_header.startswith("Bearer "):
            self.log_request(request, start_time, 401, "No token")
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Not authenticated",
                    "message": "Missing or invalid Authorization header"
                },
                headers={"WWW-Authenticate": "Bearer"}
            )

        # Извлекаем токен
        token = auth_header.replace("Bearer ", "")

        try:
            # Валидируем JWT токен
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

            # Проверяем обязательные поля в токене
            if "sub" not in payload or "user_id" not in payload:
                raise jwt.InvalidTokenError("Missing required token fields")

            request.state.user_id = payload.get("user_id")
            request.state.username = payload.get("sub")
            request.state.role = payload.get("role", "participant")

            # (Опционально) Проверяем активность пользователя в БД
            if DB_CHECK_ENABLED:
                db = SessionLocal()
                try:
                    user = db.query(models.User).filter(
                        models.User.id == request.state.user_id,
                        models.User.is_active == True
                    ).first()

                    if not user:
                        self.log_request(request, start_time, 401, "User not found")
                        return JSONResponse(
                            status_code=401,
                            content={"detail": "User inactive or not found"}
                        )
                finally:
                    db.close()

        except jwt.ExpiredSignatureError:
            self.log_request(request, start_time, 401, "Token expired")
            return JSONResponse(
                status_code=401,
                content={"detail": "Token expired"}
            )
        except jwt.InvalidTokenError as e:
            self.log_request(request, start_time, 401, f"Invalid token: {e}")
            return JSONResponse(
                status_code=401,
                content={"detail": "Invalid token", "message": str(e)}
            )
        except Exception as e:
            self.log_request(request, start_time, 401, f"Auth error: {e}")
            return JSONResponse(
                status_code=401,
                content={"detail": "Authentication failed"}
            )

        # === 4. ВЫПОЛНЯЕМ ЗАПРОС ЕСЛИ ТОКЕН ВАЛИДЕН ===
        response = await call_next(request)

        # === 5. ДОБАВЛЯЕМ SECURITY HEADERS (только для API, не для HTML) ===
        content_type = response.headers.get("content-type", "")
        if "text/html" not in content_type:
            self.add_security_headers(response)

        # === 6. ЛОГИРУЕМ УСПЕШНЫЙ ЗАПРОС ===
        self.log_request(request, start_time, response.status_code, "Authenticated")

        return response

    def is_public_path(self, path: str, method: str) -> bool:
        """
        Определяет, является ли путь публичным (не требует аутентификации).
        """
        # 1. Проверка точного совпадения
        if (path, method) in self.public_paths:
            return True

        # 2. Проверка по паттернам
        for pattern in self.public_patterns:
            if re.match(pattern, path):
                # Для турниров проверяем что это GET запрос
                if 'tournaments' in pattern and method != "GET":
                    continue
                return True

        # 3. Все статические файлы FastAPI/Swagger/ReDoc
        if path.startswith(("/static/", "/docs", "/redoc")):
            return True

        # Все остальные пути требуют аутентификации
        return False

    def add_security_headers(self, response):
        """
        Добавляет security headers ко всем ответам.
        """
        # Не добавляем security headers для HTML (документация)
        content_type = response.headers.get("content-type", "")
        if "text/html" in content_type:
            return

        security_headers = {
            "X-Content-Type-Options": "nosniff",
            "X-Frame-Options": "DENY",
            "X-XSS-Protection": "1; mode=block",
        }

        for header, value in security_headers.items():
            response.headers[header] = value

    def log_request(self, request: Request, start_time: float,
                    status_code: int, category: str = ""):
        """
        Логирует информацию о запросе.
        """
        process_time = (time.time() - start_time) * 1000
        log_msg = f"{request.method} {request.url.path} - {status_code} - {process_time:.1f}ms"

        if category:
            log_msg = f"[{category}] {log_msg}"

        if status_code >= 400:
            print(f"❌ {log_msg}")
        else:
            print(f"✅ {log_msg}")