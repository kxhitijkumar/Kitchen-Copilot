from sqlalchemy import Column, Integer, String, Float, JSON, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Updated to match the new Docker credentials and port 5433
DATABASE_URL = "postgresql://admin:secretpassword@127.0.0.1:5433/kitchencopilot"

Base = declarative_base()

class Source(Base):
    __tablename__ = "sources"
    id = Column(Integer, primary_key=True)
    url = Column(String, unique=True)
    credibility_score = Column(Float, default=0.8)

class RecipeRecord(Base):
    __tablename__ = "recipes"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    content = Column(JSON)

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    # This creates the tables if they don't exist
    Base.metadata.create_all(bind=engine)