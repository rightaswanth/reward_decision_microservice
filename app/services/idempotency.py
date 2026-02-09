import json
from typing import Optional
from app.db.redis import get_redis_client
from app.core.logging import logger

class IdempotencyService:
    """
    Idempotency Layer - Prevents duplicate rewards.
    
    Key format: idem:{txn_id}:{user_id}:{merchant_id}
    """
    
    def __init__(self):
        self.redis_client = get_redis_client()
        self.ttl = 86400 
    
    async def check_duplicate(self, txn_id: str, user_id: str, merchant_id: str) -> Optional[dict]:
        key = f"idem:{txn_id}:{user_id}:{merchant_id}"
        
        if not (client := await self.redis_client.get_client()):
            return None
        
        return json.loads(result) if (result := await client.get(key)) else None
    
    
    async def store_result(self, txn_id: str, user_id: str, merchant_id: str, result: dict) -> bool:
        key = f"idem:{txn_id}:{user_id}:{merchant_id}"
        
        if not (client := await self.redis_client.get_client()):
            return False
        
        await client.setex(key, self.ttl, json.dumps(result))
        return True

idempotency_service = IdempotencyService()
