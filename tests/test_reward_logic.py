import pytest
from datetime import datetime
from app.services.persona import PersonaType

@pytest.mark.asyncio
async def test_xp_calculation_fallback(reward_service, cache):
    """Test XP calculation when amount is below monetary threshold."""
    user_id = "U_NEW"
    # Force NEW persona
    cache.set_sync(f"persona:{user_id}", PersonaType.NEW.value)
    
    # Amount 50 < 100 (CHECKOUT min)
    amount = 50
    
    response = await reward_service.decide_reward(
        txn_id="TXN_XP_Logic",
        user_id=user_id,
        merchant_id="M1",
        amount=amount,
        txn_type="UPI",
        ts=datetime.now()
    )
    
    assert response["reward_type"] == "XP"
    # Formula: amount * 10 * 1.5 = 750
    expected_xp = 50 * 10 * 1.5
    assert response["xp"] == int(expected_xp)

@pytest.mark.asyncio
async def test_reward_type_checkout(reward_service, cache):
    """Test CHECKOUT reward for eligible amount."""
    user_id = "U_CHECKOUT"
    cache.set_sync(f"persona:{user_id}", PersonaType.RETURNING.value)
    
    amount = 200 # > 100
    
    response = await reward_service.decide_reward(
        txn_id="TXN_CHECKOUT_Logic",
        user_id=user_id,
        merchant_id="M1",
        amount=amount,
        txn_type="UPI",
        ts=datetime.now()
    )
    
    assert response["reward_type"] == "CHECKOUT"
    assert response["reward_value"] > 0
