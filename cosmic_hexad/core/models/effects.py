"""
Shared effect structures and helpers for items/synergies/abilities.
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class Effect:
    type: str
    value: Any
    duration: Optional[float] = None
    conditions: Optional[Dict[str, Any]] = None

