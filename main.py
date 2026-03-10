from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel, ConfigDict
from typing import List, Optional

# Database Setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./items.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Model
class ItemDB(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, nullable=True)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Schemas
class ItemBase(BaseModel):
    name: str
    description: Optional[str] = None

class Item(ItemBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

# FastAPI App
app = FastAPI(title="Items API", description="API for managing items", version="1.0.0")

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Populate some initial data if empty
def init_db(db: Session):
    if not db.query(ItemDB).first():
        sample_items = [
            ItemDB(name="Laptop", description="High performance laptop"),
            ItemDB(name="Smartphone", description="Latest model smartphone"),
            ItemDB(name="Tablet", description="10-inch screen tablet")
        ]
        db.add_all(sample_items)
        db.commit()

@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    init_db(db)
    db.close()

# Endpoints
@app.get("/items/", response_model=List[Item])
def read_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """
    Retrieve a list of items.
    """
    items = db.query(ItemDB).offset(skip).limit(limit).all()
    return items

@app.get("/items/{id}", response_model=Item)
def read_item(id: int, db: Session = Depends(get_db)):
    """
    Retrieve a specific item by its ID.
    """
    item = db.query(ItemDB).filter(ItemDB.id == id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
