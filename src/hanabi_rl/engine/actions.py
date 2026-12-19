from dataclasses import dataclass
from hanabi_rl.engine.cards import Color

# one dataclass per action type
@dataclass(frozen=True)
class Play:
    slot: int

    def __post_init__(self) -> None:
        if self.slot < 0:
            raise ValueError(f"Slot must be non-negative, got {self.slot}")

@dataclass(frozen=True)
class Discard:
    slot: int

    def __post_init__(self) -> None:
        if self.slot < 0:
            raise ValueError(f"Slot must be non-negative, got {self.slot}")

@dataclass(frozen=True)
class Clue:
    target: int
    color: Color | None = None
    rank: int | None = None

    def __post_init__(self) -> None:
        if self.color is not None and self.rank is not None:
            raise ValueError("Clue must be either color or rank, got both")
        if self.color is None and self.rank is None:
            raise ValueError("Clue must be either color or rank, got none")
        if self.target < 0:
            raise ValueError(f"Player {self.target} does not exist")

type Action = Play | Discard | Clue