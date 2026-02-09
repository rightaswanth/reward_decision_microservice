from enum import Enum
import random
from app.core.logging import logger
from app.db.redis import get_redis_client

class PersonaType(str, Enum):
    """
    User persona types for reward calculation.

    Each persona represents a different user segment with specific reward strategies
    and multipliers (1.0x to 2.5x) to drive acquisition, retention, and reactivation.
    """
    NEW = "NEW"
    RETURNING = "RETURNING"
    VIP = "VIP"
    CHURNED = "CHURNED"
    POWER = "POWER"
    DEFAULT = "DEFAULT"

class PersonaResolver:
    """
    Persona Resolver - Identifies user type.

    In production, this would call:
    - User profile service
    - Analytics system
    - ML model

    For now, we randomly assign personas for testing.
    """
    def __init__(self):
        self.redis_client = get_redis_client()
        self.ttl_seconds = 604800
    
    async def resolve_persona(self, user_id: str, amount: float) -> PersonaType:
        redis_key = f"persona:{user_id}"
        client = await self.redis_client.get_client()
        if client:
            existing_persona = await client.get(redis_key)
            if existing_persona:
                return PersonaType(existing_persona)
        
        persona = random.choice([
            PersonaType.NEW,
            PersonaType.RETURNING,
            PersonaType.VIP,
            PersonaType.CHURNED,
            PersonaType.POWER
        ])
        
        if client:
            await client.setex(redis_key, self.ttl_seconds, persona.value)
        
        return persona


persona_resolver = PersonaResolver()
