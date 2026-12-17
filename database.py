from typing import Optional
from datetime import datetime, timezone
from sqlmodel import Field, SQLModel, create_engine, Session

sqlite_url = "sqlite:///./instarkub_pro.db"
engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

class UserAccount(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, index=True)
    username: str = Field(unique=True, index=True)
    password: str
    display_name: str
    bio: str = "อนุรักษ์และพัฒนาสายพันธุ์ควายไทยแท้ 🐃🌾"
    website: str = "instarkub.farm"
    avatar_url: str = "https://images.unsplash.com/photo-1545468800-85cc9bc6ecf7?w=300&q=80"
    kub_points: int = 1500
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AppRecord(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    collection: str = Field(default="items", index=True)
    data_json: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
