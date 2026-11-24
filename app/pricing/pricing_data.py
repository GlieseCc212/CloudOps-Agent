"""Versioned demo pricing inputs. These values are not provider billing data."""

DEMO_PRICING_SOURCE = "Prototype pricing dataset — demo estimate, not live billing data"

DEMO_PRICING: dict[str, dict[str, float]] = {
    "aws": {"compute": 24.0, "database": 28.0, "storage": 4.0, "networking": 8.0, "fit_score": 93.0},
    "azure": {"compute": 25.0, "database": 31.0, "storage": 4.0, "networking": 8.0, "fit_score": 90.0},
    "gcp": {"compute": 22.0, "database": 29.0, "storage": 4.0, "networking": 7.0, "fit_score": 92.0},
}
