class RewardCalculator:
    """
    Service for calculating transaction rewards and experience points.
    """
    def calculate_xp(
        self,
        amount: float,
        xp_per_rupee: float,
        max_xp_per_txn: int,
        persona_multiplier: float
    ) -> int:
        xp = amount * xp_per_rupee * persona_multiplier
        return int(min(xp, max_xp_per_txn))
    
    
    def calculate_reward(
        self,
        amount: float,
        rate: float,
        cap: float,
        persona_multiplier: float
    ) -> int:
        """
        Generic reward calculation.
        """
        reward = amount * rate * persona_multiplier
        return int(min(reward, cap))

    def calculate_checkout_reward(self, *args, **kwargs):
        return self.calculate_reward(*args, **kwargs)

    def calculate_gold_reward(self, *args, **kwargs):
        return self.calculate_reward(*args, **kwargs)

reward_calculator = RewardCalculator()
