from dataclasses import dataclass
from enum import StrEnum

COPIES_PER_RANK = {1: 3,
                   2: 2,
                   3: 2,
                   4: 2,
                   5: 1}

RANKS = tuple(COPIES_PER_RANK)

class Color(StrEnum):
    BLUE = "B"
    GREEN = "G"
    RED = "R"
    WHITE = "W"
    YELLOW = "Y"

@dataclass(frozen=True, slots=True, order=True)
class Card:
    color: Color
    rank: int

    # Hook to validate input
    def __post_init__(self) -> None:
        if not isinstance(self.color, Color):
            raise TypeError(f"color must be a Color, got {self.color!r}")
        if self.rank not in RANKS:
            raise ValueError(f"rank must be between 1 to 5, inclusive, got {self.rank}")

    def __str__(self) -> str:
        return f"{self.color}{self.rank}"
    
