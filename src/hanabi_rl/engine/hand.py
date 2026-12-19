from dataclasses import dataclass, field
from hanabi_rl.engine.cards import Color, Card
from hanabi_rl.engine.knowledge import CardKnowledge

@dataclass
class HandSlot:
    """
    card stores real values
    
    CardKnowledge stores what owner knows about it
    """
    card: Card
    knowledge: CardKnowledge = field(default_factory=CardKnowledge)

class Hand:
    """
    Player's cards in order, each paired with owner's knowledge

    New cards added at the end. Removing card shifts later cards down by one
    """
    def __init__(self) -> None:
        # init empty hand
        self._slots: list[HandSlot] = []

    def add(self, card: Card) -> None:
        self._slots.append(HandSlot(card))

    def remove(self, slot: int) -> Card:
        if not 0 <= slot < len(self._slots):
            raise IndexError(f"slot {slot} out of range for hand of {len(self._slots)}")
        return self._slots.pop(slot).card

    def __len__(self) -> int:
        return len(self._slots)

    def slots_with_color(self, color: Color) -> list[int]:
        """Determine which slots contain color"""
        contains_color = []
        for i, slot in enumerate(self._slots):
            if slot.card.color == color:
                contains_color.append(i)

        return contains_color

    def update_color_clue(self, color:Color) -> list[int]:
        """Apply color clue to every card in hand, return touched slots"""
        touched = self.slots_with_color(color)
        for i, slot in enumerate(self._slots):
            slot.knowledge.update_color_clue(color, touched=i in touched)
        return touched

    def slots_with_rank(self, rank: int) -> list[int]:
        contains_rank = []
        for i, slot in enumerate(self._slots):
            if slot.card.rank == rank:
                contains_rank.append(i)

        return contains_rank

    def update_rank_clue(self, rank: int) -> list[int]:
        touched = self.slots_with_rank(rank)
        for i, slot in enumerate(self._slots):
            slot.knowledge.update_rank_clue(rank, touched=i in touched)
        return touched

    @property
    def cards(self) -> tuple[Card, ...]:
        return tuple(s.card for s in self._slots)

    @property
    def knowledge(self) -> tuple[CardKnowledge, ...]:
        return tuple(s.knowledge for s in self._slots)
