import random

import pytest
from hanabi_rl.engine.cards import Card, Color
from hanabi_rl.engine.deck import Deck
from hanabi_rl.engine.hand import CardKnowledge
from hanabi_rl.engine.state import GameState


@pytest.mark.parametrize("num_players", [0, 1, 6])
def test_gamestate_init_player_count(num_players):
    with pytest.raises(ValueError, match="Player count"):
        GameState(num_players, Deck.shuffled(random.Random(0)))


def test_gamestate_init_dealt_hands():
    s = GameState(2, Deck.shuffled(random.Random(0)))
    assert [len(h) for h in s.hands] == [5, 5]
    assert s.hands[0] is not s.hands[1]
    assert len(s.deck) == 40


@pytest.mark.parametrize("num_players, hand_size", [(2, 5), (3, 5), (4, 4), (5, 4)])
def test_hand_sizes_and_deck_size(num_players, hand_size):
    s = GameState(num_players, Deck.shuffled(random.Random(0)))
    assert all(len(h) == hand_size for h in s.hands)
    assert len(s.deck) == 50 - num_players * hand_size


def test_starting_values():
    s = GameState(2, Deck.shuffled(random.Random(0)))
    assert s.hints == 8
    assert s.lives == 3
    assert s.discard_pile == []
    assert all(rank == 0 for rank in s.fireworks.values())
    assert set(s.fireworks) == set(Color)
    assert s.current_player == 0
    assert s.final_round is None
    assert s.score == 0
    assert s.is_over == False


def test_round_robin_dealing_order():
    cards = [
        Card(c, r) for r in (1, 2) for c in Color
    ]  # 10 distinct cards: B1 G1 R1 W1 Y1 B2 G2 R2 W2 Y2
    s = GameState(2, Deck(cards))
    assert s.hands[0].cards == tuple(cards[0::2])  # positions 0, 2, 4, 6, 8
    assert s.hands[1].cards == tuple(cards[1::2])  # positions 1, 3, 5, 7, 9


def test_deck_too_small_raises():
    with pytest.raises(ValueError, match="Insufficient cards"):
        GameState(2, Deck([Card(Color.RED, 1)] * 9))


def test_dealt_cards_have_fresh_knowledge():
    s = GameState(2, Deck.shuffled(random.Random(0)))
    for hand in s.hands:
        assert all(k == CardKnowledge() for k in hand.knowledge)


def test_new_game_same_seed_same_hands():
    a = GameState.new_game(2, random.Random(7))
    b = GameState.new_game(2, random.Random(7))
    assert [h.cards for h in a.hands] == [h.cards for h in b.hands]


def test_new_game_different_seeds_different_hands():
    a = GameState.new_game(2, random.Random(1))
    b = GameState.new_game(2, random.Random(2))
    assert [h.cards for h in a.hands] != [h.cards for h in b.hands]


def test_new_game_score_is_zero_and_not_over():
    s = GameState.new_game(2, random.Random(0))
    assert s.score == 0
    assert not s.is_over


def test_score_sums_fireworks():
    s = GameState.new_game(2, random.Random(0))
    s.fireworks[Color.RED] = 3
    s.fireworks[Color.BLUE] = 2
    assert s.score == 5


def test_no_lives_left_ends_game():
    s = GameState.new_game(2, random.Random(0))
    s.lives = 0
    assert s.is_over


def test_no_lives_left_scores_zero():
    s = GameState.new_game(2, random.Random(0))
    s.fireworks[Color.RED] = 3
    s.lives = 0
    assert s.score == 0


def test_perfect_score_ends_game():
    s = GameState.new_game(2, random.Random(0))
    for color in Color:
        s.fireworks[color] = 5
    assert s.score == 25
    assert s.is_over


def test_one_life_left_not_over():
    s = GameState.new_game(2, random.Random(0))
    s.lives = 1
    assert not s.is_over
