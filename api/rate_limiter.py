import time
import uuid
from fastapi import Request, HTTPException, Depends, status
import redis.asyncio as redis

from core.redis_client import get_redis
from api.deps import get_optional_current_user
from models.user import UserModel

RATE_LIMITS = {
    "anonymous": (2, 60),
    "authenticated": (10, 60)
}

async def rate_limit(
    request: Request, 
    current_user: UserModel | None = Depends(get_optional_current_user),
    r: redis.Redis = Depends(get_redis)
):
    user_id = str(current_user.id) if current_user else None
    
    identity = user_id or request.client.host
    limit_type = "authenticated" if user_id else "anonymous"
    
    limit, period = RATE_LIMITS[limit_type]
    
    now = int(time.time())
    window_start = now - period
    key = f"rate_limit_{limit_type}_{identity}"

    await r.zremrangebyscore(key, min=0, max=window_start)
    
    request_count = await r.zcard(key)
    
    if request_count >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS, 
            detail="Too many requests. Please try again later."
        )
    
    member = f"{now}_{uuid.uuid4()}"
    await r.zadd(key, {member: now})
    
    await r.expire(key, period)