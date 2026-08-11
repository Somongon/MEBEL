"""
Подключение к базе данных PostgreSQL
"""
import logging
from sqlalchemy import create_engine, event, Engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool

from backend.config import settings

logger = logging.getLogger(__name__)

# Создаём движок SQLAlchemy
engine = create_engine(
    settings.database_url,
    poolclass=NullPool if settings.app_env == "production" else None,
    echo=settings.app_debug,  # Выводить SQL запросы в логи если debug=True
)

# Фабрика сессий
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Базовый класс для моделей
Base = declarative_base()


# Событие для логирования SQL ошибок
@event.listens_for(Engine, "connect")
def set_sqlite_pragma(dbapi_conn, connection_record):
    """Включаем foreign keys"""
    if "postgresql" not in settings.database_url:
        return
    cursor = dbapi_conn.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def get_db() -> Session:
    """
    Зависимость для получения сессии БД в FastAPI
    
    Использование в маршруте:
        @app.get("/items/")
        def read_items(db: Session = Depends(get_db)):
            return db.query(Item).all()
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Создаёт все таблицы из моделей"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("✅ Таблицы БД созданы успешно")
    except Exception as e:
        logger.error(f"❌ Ошибка создания таблиц: {e}")
        raise


def drop_db():
    """⚠️ ОПАСНО: Удаляет все таблицы. Используется только для тестирования"""
    try:
        Base.metadata.drop_all(bind=engine)
        logger.warning("⚠️ Все таблицы удалены")
    except Exception as e:
        logger.error(f"❌ Ошибка удаления таблиц: {e}")
        raise
