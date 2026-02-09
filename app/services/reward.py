import uuid
from typing import Dict
from datetime import datetime

from app.services.idempotency import idempotency_service
from app.services.cooldown import cooldown_service
from app.services.persona import persona_resolver
from app.services.policy import policy_engine
from app.services.cac import cac_manager
from app.services.reward_calculator import reward_calculator
from app.core.logging import logger
from app.core.errors import RewardDecisionError

async def decide_reward(
    txn_id: str,
    user_id: str,
    merchant_id: str,
    amount: float,
    txn_type: str,
    ts: datetime
) -> dict:
    """
    Main Reward Decision Orchestration.

    Args:
        txn_id: Unique transaction identifier for idempotency.
        user_id: Unique identifier for the user.
        merchant_id: Unique identifier for the merchant.
        amount: The transaction amount.
        txn_type: The type of transaction.
        ts: Transaction timestamp.
        db: SQLAlchemy database session.

    Returns:
        dict: A dictionary containing the final reward value, type, and metadata.

    Flow:
        1. Idempotency check
        2. Persona resolution
        3. Cooldown check (returns basic XP if active)
        4. CAC budget check (returns basic XP if exhausted)
        5. Reward calculation
        6. CAC cap check and update (returns XP if cap exceeded)
        7. Update cooldown
        8. Store result
        9. Return response
    """
    reason_codes = []
    meta = {}
    
    try:
        if existing_decision := await idempotency_service.check_duplicate(txn_id, user_id, merchant_id):
            return existing_decision
            
        persona_type = (await persona_resolver.resolve_persona(user_id, amount)).value
        persona_multiplier = policy_engine.get_persona_multiplier(persona_type)
        
        meta.update({
            "persona": persona_type,
            "persona_multiplier": persona_multiplier
        })
        
        is_cooldown_active, remaining_seconds = await cooldown_service.check_cooldown(
            user_id, policy_engine.get_cooldown_seconds()
        )

        if is_cooldown_active:
            reason_codes.append("COOLDOWN_ACTIVE")
            return await _get_standard_xp_response(
                txn_id, user_id, merchant_id, amount, txn_type, ts,
                policy_engine.policy_version, reason_codes,
                persona_multiplier=persona_multiplier,
                persona_name=persona_type
            )
        
        reward_type, reward_config, has_budget = await cac_manager.has_budget_available(user_id, amount, persona_type)
        policy_version = policy_engine.policy_version
        
        if not has_budget:
            reason_codes.append("CAC_BUDGET_EXHAUSTED")
            return await _get_standard_xp_response(
                txn_id, user_id, merchant_id, amount, txn_type, ts,
                policy_version, reason_codes,
                persona_multiplier=persona_multiplier,
                persona_name=persona_type
            )
        
        if reward_type == "CHECKOUT":
            rate_key, cap_key = "percentage", "max_reward"
        elif reward_type == "GOLD":
            rate_key, cap_key = "mg_per_rupee", "max_gold_per_txn"
        else:
            rate_key, cap_key = "xp_per_rupee", "max_xp_per_txn"
        
        proposed_reward = reward_calculator.calculate_reward(
            amount,
            reward_config.get(rate_key),
            reward_config.get(cap_key),
            persona_multiplier
        )
        
        is_allowed, cac_reason, allowed_amount = await cac_manager.check_and_update_cap(
            user_id, proposed_reward, persona_type
        )
        
        if is_allowed:
            reward_value = int(allowed_amount)
            xp = 0
            if cac_reason:
                reason_codes.append(cac_reason)
        else:
            reason_codes.append(cac_reason)
            reason_codes.append("FALLBACK_TO_XP")
            meta["cac_fallback"] = True
            
            return await _get_standard_xp_response(
                txn_id, user_id, merchant_id, amount, txn_type, ts,
                policy_version, reason_codes,
                persona_multiplier=persona_multiplier,
                persona_name=persona_type
            )

        
        result = {
            "decision_id": str(uuid.uuid4()),
            "policy_version": policy_version,
            "reward_type": reward_type,
            "reward_value": reward_value,
            "xp": xp,
            "reason_codes": reason_codes if reason_codes else ["SUCCESS"],
            "meta": {
                **meta,
                "txn_id": txn_id,
                "amount": amount,
                "txn_type": txn_type,
                "timestamp": ts.isoformat()
            }
        }
        
        await cooldown_service.update_cooldown(user_id, policy_engine.get_cooldown_seconds())       
        await idempotency_service.store_result(txn_id, user_id, merchant_id, result)
        return result
        
    except Exception as e:
        logger.error(f"Error in reward decision: {e}")
        raise RewardDecisionError(f"Reward decision failed: {str(e)}") from e

async def _get_standard_xp_response(
    txn_id: str,
    user_id: str,
    merchant_id: str,
    amount: float,
    txn_type: str,
    ts: datetime,
    policy_version: str,
    reason_codes: list,
    persona_multiplier: float = 1.0,
    persona_name: str = "STANDARD"
) -> dict:
    """
    Calculate and return the standard XP reward response.

    Args:
        txn_id: Unique transaction identifier.
        user_id: Unique identifier for the user.
        merchant_id: Unique identifier for the merchant.
        amount: The transaction amount.
        txn_type: The type of transaction.
        ts: Transaction timestamp.
        policy_version: Current version of the reward policy.
        reason_codes: List of reasons for the current reward decision.
        persona_multiplier: Multiplier based on user persona.
        persona_name: Name of the user persona.

    Returns:
        dict: The reward decision response containing XP value and metadata.
    """
    xp_config = policy_engine.get_reward_config("XP")
    
    meta = {
        "txn_id": txn_id,
        "amount": amount,
        "txn_type": txn_type,
        "timestamp": ts.isoformat(),
        "persona": persona_name
    }
    
    if persona_name != "STANDARD":
        meta["persona_multiplier"] = persona_multiplier
        if "FALLBACK_TO_XP" in reason_codes:
            meta["cac_fallback"] = True
            
    if not xp_config.get("enabled") or amount < xp_config.get("min_txn_amount"):
        if not xp_config.get("enabled"):
            reason_codes.append("XP_DISABLED")
        else:
            reason_codes.append("BELOW_MIN_AMOUNT_XP")
        
        result = _create_ineligible_response(txn_id, policy_version, reason_codes, meta)
        await idempotency_service.store_result(txn_id, user_id, merchant_id, result)
        return result
    
    xp_value = reward_calculator.calculate_xp(
        amount,
        xp_config.get("xp_per_rupee"),
        xp_config.get("max_xp_per_txn"),
        persona_multiplier
    )
    
    result = {
        "decision_id": str(uuid.uuid4()),
        "policy_version": policy_version,
        "reward_type": "XP",
        "reward_value": xp_value,
        "xp": xp_value,
        "reason_codes": reason_codes,
        "meta": meta
    }
    
    await idempotency_service.store_result(txn_id, user_id, merchant_id, result)
    return result


def _create_ineligible_response(txn_id: str, policy_version: str, reason_codes: list, meta: dict) -> dict:
    """
    Create response for ineligible transactions.
    """
    return {
        "decision_id": str(uuid.uuid4()),
        "policy_version": policy_version,
        "reward_type": "XP",
        "reward_value": 0,
        "xp": 0,
        "reason_codes": reason_codes,
        "meta": {**meta, "txn_id": txn_id}
    }




