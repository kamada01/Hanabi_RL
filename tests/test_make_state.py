import pytest
from hanabi_rl.engine.cards import RANKS, Card, Color

R1, R2, R3, R4, R5 = (Card(Color.RED, r) for r in RANKS)
B1, B2, B3, B4, B5 = (Card(Color.BLUE, r) for r in RANKS)


def test_deals_hands(make_state):
    hands = [[R1, R2, R3, R4, R5], [B1, B2, B3, B4, B5]]
    state = make_state(hands=hands)
    assert state.hands[0].cards == tuple(hands[0])
    assert state.hands[1].cards == tuple(hands[1])


def test_deck_cards_are_drawn_next(make_state):
    state = make_state(hands=[[R1] * 5, [B1] * 5], deck_cards=[R2, B2])
    assert state.deck.cards == (R2, B2)


def test_no_deck_cards_means_empty_deck(make_state):
    state = make_state(hands=[[R1] * 5, [B1] * 5])
    assert len(state.deck) == 0


def test_overrides_are_applied(make_state):
    state = make_state(hands=[[R1] * 5, [B1] * 5], hints=5, lives=1, current_player=1)
    assert (state.hints, state.lives, state.current_player) == (5, 1, 1)


def test_partial_fireworks_leave_other_colours_at_zero(make_state):
    state = make_state(hands=[[R1] * 5, [B1] * 5], fireworks={Color.RED: 3})
    assert state.fireworks[Color.RED] == 3
    assert all(state.fireworks[c] == 0 for c in Color if c != Color.RED)


def test_four_players_with_four_card_hands(make_state):
    hands = [[R1] * 4, [R2] * 4, [B1] * 4, [B2] * 4]
    state = make_state(hands=hands)
    assert [h.cards for h in state.hands] == [tuple(h) for h in hands]


def test_wrong_hand_size_raises(make_state):
    with pytest.raises(ValueError, match="need 5"):
        make_state(hands=[[R1] * 5, [B1] * 4])
