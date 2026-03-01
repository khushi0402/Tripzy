# main.py
from fastapi import FastAPI
from app.database import Base, engine
from app.routers import auth, rides  # users.py optional for now

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Tripzy - FastAPI Backend")

app.include_router(auth.router)
app.include_router(rides.router)