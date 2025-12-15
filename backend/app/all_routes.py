from fastapi import APIRouter
from backend.app.routes.auth import router as auth
from backend.app.routes.matches import router as matches
from backend.app.routes.participants import router as participants
from backend.app.routes.referees import router as referees
from backend.app.routes.tournaments import router as tournaments
from backend.app.routes.users import router as users

routers = APIRouter()

routers.include_router(auth)
routers.include_router(users)
routers.include_router(matches)
routers.include_router(participants)
routers.include_router(referees)
routers.include_router(tournaments)
