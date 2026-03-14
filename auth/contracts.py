from dataclasses import dataclass


@dataclass(frozen=True)
class AuthPolicy:
    access_token_minutes: int = 60
    password_min_length: int = 8
    jwt_algorithm: str = "HS256"
