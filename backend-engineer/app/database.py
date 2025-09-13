from databases import Database
from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql+asyncpg://interview_user:interview_password@localhost:5000/interview_db"

database = Database(DATABASE_URL)
metadata = MetaData()
print(1)
engine = create_engine(
    DATABASE_URL.replace("asyncpg", "psycopg2")
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
