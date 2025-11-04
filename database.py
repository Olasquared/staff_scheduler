from sqlalchemy import create_engine, Column, Integer, String, Table, MetaData
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./staff_scheduler.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
metadata = MetaData()

# Staff table
staff_table = Table(
    "staff",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("name", String, nullable=False),
    Column("role", String, nullable=False),
)

# Shift table
shift_table = Table(
    "shifts",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("staff_id", Integer, nullable=False),
    Column("shift_time", String, nullable=False),
)

metadata.create_all(engine)
SessionLocal = sessionmaker(bind=engine)
