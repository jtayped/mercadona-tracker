import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.models import Base
from dotenv import load_dotenv

load_dotenv()

# We default to local test SQLite if no postgres url is provided in the environment
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./mercadona.db")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
    
    # If using postgres, we assume it's our timescaledb container and setup the hypertable
    if "postgresql" in DATABASE_URL:
        with engine.connect() as conn:
            # Check if hypertable already exists using timescaledb views
            result = conn.execute(text("SELECT * FROM timescaledb_information.hypertables WHERE hypertable_name = 'price_history';"))
            if result.fetchone() is None:
                # Transform the standard table into a TimescaleDB hypertable
                # Using 'timestamp' as the partition column
                conn.execute(text("SELECT create_hypertable('price_history', by_range('timestamp'));"))
                conn.commit()
