from datetime import datetime
from typing import Tuple, Optional
from app.db.redis import get_redis_client
from app.core.logging import logger
from app.services.policy import policy_engine


class CACManager:
    """
    CAC Manager - Customer Acquisition Cost controller.

    This protects company money by enforcing daily spend limits.
    """
    PERSONA_KEYS = {
        "NEW": "new_user_cap",
        "VIP": "vip_cap",
        "POWER": "power_cap",
        "CHURNED": "churned_cap"
    }

    def __init__(self):
        self.redis_client = get_redis_client()
        self.daily_cap_per_user = 500
        self.new_user_cap = 200
        self.returning_user_cap = 100
    
    def _get_cac_key(self, user_id: str) -> str:
        today = datetime.now().strftime("%Y-%m-%d")
        return f"cac:{user_id}:{today}"
    
    def _get_persona_cap(self, persona: str) -> float:
        """
        Get CAC cap for a specific persona.
        """
        cac_settings = policy_engine.policy_config.get("cac_settings", {})
        default_cap = cac_settings.get("returning_user_cap", self.returning_user_cap)
        config_key = self.PERSONA_KEYS.get(persona)
        cap = cac_settings.get(config_key) if config_key else None
        return cap if cap is not None else default_cap
    
    async def get_today_spend(self, user_id: str) -> float:
        key = self._get_cac_key(user_id)
        client = await self.redis_client.get_client()
        if not client:
            return 0.0
        spend = await client.get(key)
        return float(spend) if spend else 0.0
    
    async def has_budget_available(self, user_id: str, amount: float, persona: str) -> Tuple[Optional[str], Optional[dict], bool]:
        current_spend = await self.get_today_spend(user_id)
        current_cap = self._get_persona_cap(persona)

        if current_spend < current_cap:
            preferences = policy_engine.policy_config.get("preferences", {})
            reward_types = policy_engine.policy_config.get("reward_types", {})
            
            if preferences.get("prefer_checkout", True):
                checkout_config = reward_types.get("CHECKOUT", {})
                if checkout_config.get("enabled", False) and amount >= checkout_config.get("min_txn_amount", 0):
                    return "CHECKOUT", checkout_config, True
            
            gold_config = reward_types.get("GOLD", {})
            if gold_config.get("enabled", False) and amount >= gold_config.get("min_txn_amount", 0):
                return "GOLD", gold_config, True

        return None, None, False

    
    async def check_and_update_cap(
        self, 
        user_id: str, 
        proposed_reward: float, 
        persona: str
    ) -> Tuple[bool, Optional[str], float]:
        current_spend = await self.get_today_spend(user_id)
        cap = self._get_persona_cap(persona)
        
        if current_spend + proposed_reward > cap:
            logger.warning(f"CAC cap exceeded for {user_id}: {current_spend} + {proposed_reward} > {cap}")
            return False, "CAC_CAP_EXCEEDED", 0.0
        
        await self._update_spend(user_id, current_spend + proposed_reward)
        return True, None, proposed_reward
    
    
    async def _update_spend(self, user_id: str, new_spend: float) -> bool:
        key = self._get_cac_key(user_id)
        client = await self.redis_client.get_client()
        if not client:
            return False
        await client.setex(key, 86400, str(new_spend))
        return True

cac_manager = CACManager()
