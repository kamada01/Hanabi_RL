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

type Action = Play | Discard | Clue