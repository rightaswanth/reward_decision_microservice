import pytest
from datetime import datetime
from app.services.persona import PersonaType

@pytest.mark.asyncio
async def test_cac_cap_exceeded_fallback_to_xp(reward_service, cache):
    """
    Test fallback to XP when CAC cap is exceeded.
    """
    user_id = "U_CAC"
    today = datetime.now().strftime("%Y-%m-%d")

    # Set Persona NEW (cap=200). Use value string "NEW"
    cache.set_sync(f"persona:{user_id}", PersonaType.NEW.value)
    
    # Simulate user already spent 190
    cache.set_sync(f"cac:{user_id}:{today}", 190)

    # Request large reward
    # Amount 500, check percentage is 5% -> 25 reward.
    # Total new spend = 190 + 25 = 215 > 200 cap.
    
    amount = 500
    
    response = await reward_service.decide_reward(
        txn_id="TXN_CAC_Limit",
        user_id=user_id,
        merchant_id="M1",
        amount=amount,
        txn_type="UPI",
        ts=datetime.now()
    )
    
    assert response["reward_type"] == "XP"
    assert response["reward_value"] == response["xp"]
    assert response["xp"] > 0
