from dataclasses import FrozenInstanceError

import pytest
from hanabi_rl.engine.cards import COPIES_PER_RANK, Card, Color


# test every legal color/rank combo works and keep values
@pytest.mark.parametrize("color", list(Color))
@pytest.mark.parametrize("rank", range(1, 6))
def test_all_card_created(color, rank):
    card = Card(color=color, rank=rank)
    assert card.rank == rank
    assert card.color == color


# ranks outside 1-5 raise ValueError
@pytest.mark.parametrize("rank", [0, 6, -1])
def test_invalid_rank(rank):
    with pytest.raises(ValueError):
        Card(color=Color.RED, rank=rank)


# plain string color raises TypeError
@pytest.mark.parametrize("color", ["R", "RED", None, 1])
def test_invalid_color(color):
    with pytest.raises(TypeError):
        Card(color=color, rank=1)


# test cards cannot be changed
def test_is_frozen():
    c = Card(color=Color.WHITE, rank=3)
    with pytest.raises(FrozenInstanceError):
        c.rank = 1


# test two separately created red 3s are ==
def test_cards_equal():
    c1 = Card(color=Color.RED, rank=3)
    c2 = Card(color=Color.RED, rank=3)
    assert c1 == c2
    assert c1 is not c2


def test_cards_hashable():
    cards = {
        Card(color=Color.RED, rank=3),
        Card(color=Color.RED, rank=3),
        Card(color=Color.BLUE, rank=3),
    }
    assert len(cards) == 2


def test_cards_as_dct_key():
    counts = {Card(color=Color.RED, rank=1): 3}
    assert counts[Card(color=Color.RED, rank=1)] == 3


def test_str_short():
    assert (str(Card(color=Color.RED, rank=3))) == "R3"


def test_copies_per_work():
    assert sum(COPIES_PER_RANK.values()) == 10
