
from fastapi import FastAPI
from sqlmodel import SQLModel

from app.db import engine
from app import models
from app.routers import users, notes, ai

SQLModel.metadata.create_all(engine)

app = FastAPI(title="Smart Notes API")

app.include_router(users.router)
app.include_router(notes.router)
app.include_router(ai.router)


@app.get("/")
def home():
    return {"message": "Welcome to Smart Notes API"}


@app.get("/healthz")
def health_check():
    return {"status": "healthy"}
