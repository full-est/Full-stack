from fastapi import FastAPI
from backend.app.all_routes import routers
from backend.app.database import Base, engine
from starlette.middleware.cors import CORSMiddleware
from backend.app.middleware.security_middleware import SecurityMiddleware


Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(SecurityMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check
@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy", "service": "tournament-api"}

app.include_router(routers)

@app.get("/")
def root():
    return {
        "message": "Tournament Management System API",
        "docs": "/docs",
        "redoc": "/redoc",
        "version": "1.0.0",
        "endpoints": [
            "/auth - Authentication",
            "/tournaments - Tournaments management",
            "/participants - Participants registration",
            "/matches - Matches and results",
            "/referees - Referees management",
            "/users - Users management (admin)"
        ]
    }