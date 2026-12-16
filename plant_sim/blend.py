"""Trim blending to a target chemical lean (CL) using X-ray analyzer results (TRM-XR-01).

Pearson square: kg of lean trim and fat trim needed to reach a target CL for a combo.
Example: 50CL fat trim + 90CL lean trim -> 81CL target for ground beef.
"""
from __future__ import annotations


def pearson_square(cl_low: float, cl_high: float, target: float, total_kg: float) -> tuple[float, float]:
    if not cl_low < target < cl_high:
        raise ValueError("target must be between the two trim CL values")
    parts_high = target - cl_low
    parts_low = cl_high - target
    kg_high = total_kg * parts_high / (parts_high + parts_low)
    return round(total_kg - kg_high, 1), round(kg_high, 1)


def blended_cl(lots: list[tuple[float, float]]) -> float:
    """lots = [(kg, CL)] -> weighted CL."""
    kg = sum(k for k, _ in lots)
    return round(sum(k * c for k, c in lots) / kg, 2)
