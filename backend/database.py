from sqlalchemy import create_engine, inspect, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./feedback.db"

# create_engine with check_same_thread: False is needed for SQLite specifically
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def ensure_database_schema():
    """Migrate older SQLite databases to include auth fields added in later versions."""
    with engine.begin() as conn:
        inspector = inspect(conn)
        if not inspector.has_table("users"):
            return

        columns = [col["name"] for col in inspector.get_columns("users")]
        if "is_blocked" not in columns:
            conn.execute(text("ALTER TABLE users ADD COLUMN is_blocked BOOLEAN DEFAULT 0 NOT NULL"))


ensure_database_schema()

# Dependency to get db session in FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
