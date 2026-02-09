import json
from pathlib import Path
from typing import Dict
from app.core.logging import logger
from app.core.errors import ConfigurationError

class PolicyEngine:
    """
    Policy Engine for config-driven business rules.

    Provides a mechanism to manage business logic through configuration,
    allowing rules to be updated without code changes.
    """
    def __init__(self):
        self.policy_config = self._load_policy()
        self.policy_version = self.policy_config.get("policy_version", "v1.0.0")
    
    def _load_policy(self) -> Dict:
        """
        Load policy configuration from JSON file.
        """
        try:
            policy_path = Path(__file__).parent.parent / "core" / "policy.json"
            if not policy_path.exists():
                raise ConfigurationError(f"Policy file not found: {policy_path}")
                
            with open(policy_path, 'r') as f:
                config = json.load(f)
                logger.info(f"Policy loaded: version {config.get('policy_version')}")
                return config
        except Exception as e:
            logger.error(f"Error loading policy configuration: {e}")
            raise ConfigurationError(f"Failed to load policy: {e}") from e
    
    def get_cooldown_seconds(self) -> int:
        return self.policy_config.get("cooldown_seconds")
 
    def get_reward_config(self, reward_type: str) -> Dict:
        return self.policy_config.get("reward_types", {}).get(reward_type, {})
    
    def get_persona_multiplier(self, persona: str) -> float:
        return self.policy_config.get("persona_multipliers", {}).get(persona, 1.0)

policy_engine = PolicyEngine()
