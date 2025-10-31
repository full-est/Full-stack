from fastapi import FastAPI
from all_routes import routers

app = FastAPI()

app.include_router(routers)
