from collections import defaultdict, deque
from time import time

from fastapi import HTTPException, Request
from starlette.middleware.base import BaseHTTPMiddleware


class InMemoryRateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 120):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self._windows: dict[str, deque[float]] = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/health"):
            return await call_next(request)

        ip = request.client.host if request.client else "unknown"
        now = time()
        window = self._windows[ip]

        while window and now - window[0] > 60:
            window.popleft()

        if len(window) >= self.requests_per_minute:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")

        window.append(now)
        response = await call_next(request)
        return response
