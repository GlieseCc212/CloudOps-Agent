from cloudops.services.cost import CostEstimate


def score(cost: CostEstimate, budget: float | None, fit: int, security_score: int = 90, preference_bonus: int = 0) -> int:
    budget_score = 100 if budget is None or cost.total <= budget else 20
    cost_score = max(0, 100 - int(cost.total))
    return round(.40 * fit + .25 * budget_score + .20 * security_score + .10 * cost_score + .05 * preference_bonus)
