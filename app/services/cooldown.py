from typing import Optional, Tuple
from datetime import datetime
from app.db.redis import get_redis_client
from app.core.logging import logger

class CooldownService:
    """
    Cooldown Service - Rate limiting for rewards.
    
    Uses Redis to track last reward timestamp per user.
    Cooldown period is configured in policy.json.
    """
    
    def __init__(self):
        self.redis_client = get_redis_client()
    
    async def check_cooldown(self, user_id: str, cooldown_seconds: int) -> Tuple[bool, Optional[int]]:
        if not (client := await self.redis_client.get_client()):
            return False, None
        
        if not (last_reward_ts := await client.get(f"last_reward:{user_id}")):
            return False, None
            
        elapsed_seconds = int(datetime.now().timestamp()) - int(last_reward_ts)
        
        if elapsed_seconds < cooldown_seconds:
            remaining_seconds = cooldown_seconds - elapsed_seconds
            logger.info(f"Cooldown active for user {user_id}: {remaining_seconds}s remaining")
            return True, remaining_seconds
        
        return False, None
    
    async def update_cooldown(self, user_id: str, cooldown_seconds: int):
        current_time = int(datetime.now().timestamp())
        
        if not (client := await self.redis_client.get_client()):
            logger.warning(f"Redis not available, cooldown not updated for user {user_id}")
            return
        
        await client.setex(f"last_reward:{user_id}", cooldown_seconds, str(current_time))
        logger.info(f"Updated cooldown for user {user_id}")


cooldown_service = CooldownService()
