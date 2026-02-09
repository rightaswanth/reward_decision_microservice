from fastapi import APIRouter, HTTPException
from app.schemas.reward_schemas import RewardRequest, RewardResponse
from app.services import reward as reward_service
from app.core.logging import logger

router = APIRouter()

@router.post("/decide", response_model=RewardResponse)
async def decide_reward(
    request: RewardRequest
):
    """
    Reward Decision Endpoint.

    This is the controller layer that validates the input, calls the reward service,
    and returns the response.
    """
    logger.info(f"Received reward decision request: txn={request.txn_id}, user={request.user_id}")
    
    result = await reward_service.decide_reward(
        txn_id=request.txn_id,
        user_id=request.user_id,
        merchant_id=request.merchant_id,
        amount=request.amount,
        txn_type=request.txn_type,
        ts=request.ts
    )
    
    logger.info(f"Reward decision response: {result['decision_id']}")
    
    return result
