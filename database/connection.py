"""Database connection manager with SQLAlchemy connection pool"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.pool import QueuePool
from loguru import logger

from config import DB_CONFIG


class DatabaseManager:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        db_url = (
            f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
            f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
            f"?charset={DB_CONFIG['charset']}"
        )

        self.engine = create_engine(
            db_url,
            poolclass=QueuePool,
            pool_size=DB_CONFIG["pool_size"],
            pool_recycle=DB_CONFIG["pool_recycle"],
            echo=False,
        )
        self._session_factory = sessionmaker(bind=self.engine)
        self.Session = scoped_session(self._session_factory)
        logger.info("DB connection pool initialized")

    def create_tables(self):
        from .models import Base
        Base.metadata.create_all(self.engine)
        logger.info("DB tables created/verified")

    def get_session(self):
        return self.Session()

    def close(self):
        self.Session.remove()
        self.engine.dispose()
        logger.info("DB connection pool closed")
