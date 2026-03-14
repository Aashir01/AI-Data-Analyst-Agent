from redis import Redis
from rq import Queue, Worker

from app.core.config import get_settings

settings = get_settings()

redis_conn = Redis.from_url(settings.redis_url)
analysis_queue = Queue("analysis", connection=redis_conn)


def start_worker() -> None:
    worker = Worker([analysis_queue], connection=redis_conn)
    worker.work(with_scheduler=True)


if __name__ == "__main__":
    start_worker()
