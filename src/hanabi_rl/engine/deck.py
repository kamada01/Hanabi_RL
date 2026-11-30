# Build, Shuffle Draw deck
import random
from collections import Counter
from hanabi_rl.engine.cards import COPIES_PER_RANK, Card, Color

def build_full_deck() -> list[Card]:
    """Return all 50 cards in fixed, sorted order"""
    complete_deck = []
    for color in Color:
        for rank, copies in COPIES_PER_RANK.items():
            for _ in range(copies):
                complete_deck.append(Card(rank=rank, color=color))

    return complete_deck


class Deck:
    """Draw pile, cards given in draw order: first card drawn first"""

    # Deck stored in reverse, top of deck at end of list, pop to draw
    def __init__(self, cards: list[Card]) -> None:
        reversed_cards_copy = list(reversed(cards))
        self._cards = reversed_cards_copy

    @classmethod
    def shuffled(cls, rng: random.Random) -> "Deck":
        """
        Build full deck with 50 cards, shuffle w given random number, return deck cards in shuffled order
        """
        new_deck = build_full_deck()
        rng.shuffle(new_deck)
        return cls(new_deck)

    def draw(self) -> Card:
        """
        Remove and return top card, raise IndexError if empty
        """
        if not self._cards:
            raise IndexError("Deck is empty")
        return self._cards.pop()

    def __len__(self) -> int:
        return len(self._cards)

    @property
    def cards(self) -> tuple[Card, ...]:
        return tuple(reversed(self._cards))