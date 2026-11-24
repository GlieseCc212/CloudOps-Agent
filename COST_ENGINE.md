# Cost engine

## Purpose

The cost engine provides transparent **estimates**, not guaranteed provider bills. It will break a monthly estimate into compute, database, storage, network, and other known components.

## Deterministic design

Inputs include provider, region, selected service tier, capacity/usage assumptions, and a versioned pricing source. Calculation uses explicit formulas and returns the source/version, assumptions, timestamp, and any unavailable price items.

An LLM may explain an estimate or help ask for missing assumptions. It must not invent price values.

## Planned evolution

1. Versioned mock pricing for repeatable learning and tests. **Implemented in V1** as compute, database, storage, and networking components with traffic-based formulas.
2. Provider pricing APIs/datasets where practical.
3. Comparison and constrained recommendation across providers.
4. Monitoring-backed optimization using actual observed usage.
