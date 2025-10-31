from fastapi import APIRouter
from routes.auth import router as auth
from routes.matches import router as matches
from routes.participants import router as participants
from routes.referees import router as referees
from routes.results import router as results
from routes.tournaments import router as tournaments

routers = APIRouter()

routers.include_router(auth)
routers.include_router(matches)
routers.include_router(participants)
routers.include_router(results)
routers.include_router(referees)
routers.include_router(tournaments)
