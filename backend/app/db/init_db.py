from app.db.base import Base
from app.db.session import engine
from app.models import analysis, billing, chat, dataset, user


def init_db() -> None:
    _ = (analysis, billing, chat, dataset, user)
    Base.metadata.create_all(bind=engine)
