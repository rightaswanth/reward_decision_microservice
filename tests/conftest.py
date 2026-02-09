import pytest
import sys
import os
from unittest.mock import MagicMock

# Ensure app is in path BEFORE importing
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.cac import cac_manager
from app.services.cooldown import cooldown_service
from app.services.idempotency import idempotency_service
from app.services.persona import persona_resolver
import app.services.reward as service

class InMemoryCache:
    def __init__(self):
        self.data = {}
    
    # Async methods for production code
    async def get(self, key):
        return self.data.get(key)
    
    async def set(self, key, value, ex=None):
        self.data[key] = str(value)
        return True
        
    async def setex(self, key, time, value):
        self.data[key] = str(value)
        return True
        
    async def delete(self, key):
        if key in self.data:
            del self.data[key]
            return True
        return False
        
    async def exists(self, key):
        return key in self.data
    
    async def get_client(self):
        return self
    
    # Sync helpers for test setup (direct data access)
    def set_sync(self, key, value):
        """Synchronous helper for test setup."""
        self.data[key] = str(value)
    
    def get_sync(self, key):
        """Synchronous helper for test assertions."""
        return self.data.get(key)

@pytest.fixture
def cache():
    return InMemoryCache()

@pytest.fixture
def reward_service(cache):
    """
    Fixture to provide reward service with mocked Redis.
    Patches the singleton instances in services modules.
    """
    
    cac_manager.redis_client = cache
    cooldown_service.redis_client = cache
    idempotency_service.redis_client = cache
    persona_resolver.redis_client = cache
    
    return service
