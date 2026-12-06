
from typing import Optional
from sqlmodel import SQLModel, Field


class UserCreate(SQLModel):
    username: str
    email: str
    password: str


class UserLogin(SQLModel):
    username: str
    password: str


class UserRead(SQLModel):
    id: int
    username: str
    email: str

class NoteCreate(SQLModel):
    title: str = Field(min_length=3, max_length=100)
    content: str = Field(min_length=1, max_length=5000)


class NoteRead(SQLModel):
    id: int
    title: str
    content: str
    owner_id: int


class NoteUpdate(SQLModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=100)
    content: Optional[str] = Field(default=None, min_length=1, max_length=5000)


class SummaryResponse(SQLModel):
    note_id: int
    summary: str

class AskRequest(SQLModel):
    question: str = Field(min_length=3, max_length=500)

class AskResponse(SQLModel):
    question: str
    answer: str

