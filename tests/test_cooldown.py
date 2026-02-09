import pytest
from datetime import datetime

@pytest.mark.asyncio
async def test_cooldown_blocks_monetary_reward(reward_service, cache):
    """Test cooldown blocks monetary reward."""
    user_id = "U_COOLDOWN"
    
    # Simulate recent reward (100 seconds ago)
    # Cooldown is typically 30 minutes (1800s)
    now_ts = int(datetime.now().timestamp())
    cache.set_sync(f"last_reward:{user_id}", str(now_ts - 100))
    
    request = {
        "txn_id": "TXN_COOLDOWN",
        "user_id": user_id,
        "merchant_id": "M1",
        "amount": 500,
        "txn_type": "UPI",
        "ts": datetime.now()
    }
    
    response = await reward_service.decide_reward(**request)
    
    assert response["reward_type"] == "XP"
