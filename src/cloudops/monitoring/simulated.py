def optimization_recommendation(cpu_percent: float) -> dict[str, object]:
    return {"simulated": True, "recommendation": "Downsize compute" if cpu_percent < 15 else "No change", "approval_required": True}
