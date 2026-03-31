import pymysql
from sqlalchemy import create_engine, Column, Integer, Float, String, Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import declarative_base, sessionmaker, relationship

# Database configuration
DB_USER = "root"
DB_PASS = "root"
DB_HOST = "localhost"
DB_NAME = "lpis_db"

def create_database():
    """Create the database if it doesn't exist."""
    print("Connecting to MySQL to create database...")
    try:
        connection = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS)
        cursor = connection.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME};")
        connection.commit()
        cursor.close()
        connection.close()
        print(f"Database '{DB_NAME}' created or already exists.")
    except Exception as e:
        print(f"Error creating database: {e}")

# SQLAlchemy setup
Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    
    # Relationship to life data
    life_data = relationship("LifeData", back_populates="user", cascade="all, delete-orphan")

class LifeData(Base):
    __tablename__ = 'life_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    date = Column(Date, nullable=False)
    sleep_hours = Column(Float, nullable=False)
    work_hours = Column(Float, nullable=False)
    screen_time = Column(Float, nullable=False)
    daily_expense = Column(Float, nullable=False)
    mood = Column(String(50), nullable=False)  # happy / neutral / stressed / tired
    productivity_score = Column(Integer, nullable=False)  # 0-100
    exercise_minutes = Column(Integer, nullable=False)
    social_interaction = Column(Integer, nullable=False)  # 0-10
    
    # Ensuring a user can only have one entry per date
    __table_args__ = (UniqueConstraint('user_id', 'date', name='uq_user_date'),)
    
    user = relationship("User", back_populates="life_data")

def get_engine():
    """Returns SQLAlchemy engine for lpis_db."""
    return create_engine(f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}/{DB_NAME}")

def get_session():
    """Returns a new SQLAlchemy session."""
    engine = get_engine()
    Session = sessionmaker(bind=engine)
    return Session()

def create_tables():
    """Drop existing tables and recreate them to apply schema changes securely."""
    engine = get_engine()
    print("Creating tables in the database (Dropping existing ones first)...")
    try:
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        print("Tables created successfully.")
    except Exception as e:
        print(f"Error creating tables: {e}")

if __name__ == "__main__":
    create_database()
    create_tables()
