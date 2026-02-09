import pytest
from datetime import datetime

@pytest.mark.asyncio
async def test_idempotent_reward_decision(reward_service):
    """Test that duplicate requests return cached response."""
    txn_id = "TXN_IDEM_1"
    request = {
        "txn_id": txn_id,
        "user_id": "U1",
        "merchant_id": "M1",
        "amount": 200,
        "txn_type": "UPI",
        "ts": datetime.now()
    }

    # First call
    response1 = await reward_service.decide_reward(**request)

    # Second call
    response2 = await reward_service.decide_reward(**request)

    assert response1["decision_id"] == response2["decision_id"]
    assert response1 == response2
