import random
from collections import Counter

import pytest
from hanabi_rl.engine.cards import COPIES_PER_RANK, Card, Color
from hanabi_rl.engine.deck import Deck, build_full_deck


def test_deck_has_50_cards():
    card_list = build_full_deck()
    assert len(card_list) == 50


def test_deck_has_25_distinct_cards():
    card_list = build_full_deck()
    assert len(set(card_list)) == 25


def test_deck_has_correct_copies_of_cards():
    card_list = build_full_deck()
    c = Counter(card_list)
    # assert c[Card(color=Color.RED, rank=1)] == 3
    # assert c[Card(color=Color.YELLOW, rank=5)] == 1
    for color in Color:
        for rank, copies in COPIES_PER_RANK.items():
            assert c[Card(rank=rank, color=color)] == copies, (
                f"wrong count for {Card(color=color, rank=rank)!s}"
            )
    card_list2 = build_full_deck()
    assert card_list == card_list2


# test same seed returns same order
def test_seed_deck_order():
    deck1 = Deck.shuffled(random.Random(42))
    deck2 = Deck.shuffled(random.Random(42))
    assert deck1.cards == deck2.cards


# test shuffled returns deck
def test_shuffled_returns_deck():
    assert isinstance(Deck.shuffled(random.Random(0)), Deck)


# test shuffled changes order
def test_shuffled_order():
    og_deck = build_full_deck()
    new_deck = Deck.shuffled(random.Random(0))
    assert tuple(og_deck) != new_deck.cards
    assert Counter(new_deck.cards) == Counter(og_deck)


# diff seeds diff order
def test_seeds_orders():
    seed0 = Deck.shuffled(random.Random(0))
    seed1 = Deck.shuffled(random.Random(1))
    assert seed0.cards != seed1.cards


# test deck has 50 cards
def test_50_card_deck():
    deck1 = Deck.shuffled(random.Random(0))
    assert len(deck1) == 50


# test len after 1 card drawn
def test_draw_card_length():
    r1, b2, g3 = Card(Color.RED, 1), Card(Color.BLUE, 2), Card(Color.GREEN, 3)
    deck = Deck([r1, b2, g3])
    assert deck.draw() == r1
    assert len(deck) == 2
    assert deck.draw() == b2
    assert deck.draw() == g3
    with pytest.raises(IndexError, match="empty"):
        deck.draw()
