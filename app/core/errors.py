"""
Custom exception classes for Reward Decision Service.
"""

class RewardError(Exception):
    """
    Base exception for the Reward Service.
    """
    pass

class RewardDecisionError(RewardError):
    """
    Error occurred during the reward decision process.
    """
    pass

class ConfigurationError(RewardError):
    """
    Configuration or policy loading error.
    """
    pass

class ServiceConnectionError(RewardError):
    """
    Error connecting to external services (Redis, etc.).
    """
    pass

class IdempotencyError(RewardError):
    """
    Error related to idempotency checks.
    """
    pass

class CooldownError(RewardError):
    """Error related to cooldown checks."""
    pass

class CACError(RewardError):
    """
    Error related to CAC validation.
    """
    pass
