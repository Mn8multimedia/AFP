"""Describe the delivered pixels independently of platform placement IDs."""
from math import gcd


def aspect(width: int, height: int) -> str:
    divisor = gcd(width, height)
    return f"{width // divisor}:{height // divisor}"
