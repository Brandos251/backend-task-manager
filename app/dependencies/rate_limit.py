from fastapi import HTTPException, Request, status
from redis.exceptions import RedisError

from app.core.redis import redis_client


LOGIN_RATE_LIMIT = 5
LOGIN_RATE_WINDOW_SECONDS = 60


def _get_login_rate_limit_key(client_ip: str) -> str:
    return f"rate_limit:login:{client_ip}"

async def check_login_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    cache_key = _get_login_rate_limit_key(client_ip)

    try:
        current_attempts = await redis_client.get(cache_key)

        if (current_attempts is not None and int(current_attempts) >= LOGIN_RATE_LIMIT):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Слишком много попыток входа. Попробуйте позже"
            )

    except RedisError:
        pass

async def record_failed_login(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    cache_key = _get_login_rate_limit_key(client_ip)

    try:
        current_attempts = await redis_client.incr(cache_key)

        if current_attempts == 1:
            await redis_client.expire(
                cache_key,
                LOGIN_RATE_WINDOW_SECONDS
            )
    except RedisError:
        pass

async def reset_login_rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    cache_key = _get_login_rate_limit_key(client_ip)

    try:
        await redis_client.delete(cache_key)

    except RedisError:
        pass