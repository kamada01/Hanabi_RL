import pytest
from hanabi_rl.engine.actions import Discard, Play
from hanabi_rl.engine.cards import RANKS, Card, Color
from hanabi_rl.engine.state import IllegalActionError

R1, R2, R3, R4, R5 = (Card(Color.RED, r) for r in RANKS)
B1, B2, B3, B4, B5 = (Card(Color.BLUE, r) for r in RANKS)
Y1 = Card(Color.YELLOW, 1)

HANDS = [[R1, R2, R3, R4, R5], [B1, B2, B3, B4, B5]]


def test_discarded_card_goes_to_discard_pile(make_state):
    state = make_state(hands=HANDS, hints=5)
    state.apply(Discard(slot=1))
    assert state.discard_pile == [R2]


def test_discard_gains_a_hint(make_state):
    state = make_state(hands=HANDS, hints=5)
    state.apply(Discard(slot=0))
    assert state.hints == 6


def test_discard_at_max_hints_is_illegal(make_state):
    state = make_state(hands=HANDS, deck_cards=[Y1], hints=8)
    with pytest.raises(IllegalActionError, match="max"):
        state.apply(Discard(slot=0))
    assert state.hands[0].cards == (R1, R2, R3, R4, R5)
    assert state.hints == 8
    assert state.discard_pile == []
    assert len(state.deck) == 1
    assert state.action_history == []


@pytest.mark.parametrize("slot", [5, 9])
def test_discard_missing_slot_is_illegal(make_state, slot):
    state = make_state(hands=HANDS, hints=5)
    with pytest.raises(IllegalActionError, match="does not exist"):
        state.apply(Discard(slot=slot))


def test_discard_draws_replacement_at_end(make_state):
    state = make_state(hands=HANDS, deck_cards=[Y1], hints=5)
    state.apply(Discard(slot=0))
    assert state.hands[0].cards == (
        R2,
        R3,
        R4,
        R5,
        Y1,
    )  # shifted down, new card at the end
    assert len(state.deck) == 0


def test_discard_with_empty_deck_shrinks_hand(make_state):
    state = make_state(hands=HANDS, hints=5)
    state.apply(Discard(slot=0))
    assert state.hands[0].cards == (R2, R3, R4, R5)


def test_discard_only_affects_current_player(make_state):
    state = make_state(hands=HANDS, hints=5, current_player=1)
    state.apply(Discard(slot=0))
    assert state.hands[0].cards == (R1, R2, R3, R4, R5)
    assert state.hands[1].cards == (B2, B3, B4, B5)
    assert state.discard_pile == [B1]


def test_discard_is_recorded_in_history(make_state):
    state = make_state(hands=HANDS, hints=5)
    state.apply(Discard(slot=2))
    assert state.action_history == [Discard(slot=2)]


def test_no_action_allowed_when_game_is_over(make_state):
    state = make_state(hands=HANDS, hints=5, lives=0)
    with pytest.raises(IllegalActionError, match="over"):
        state.apply(Discard(slot=0))


def test_unimplemented_action_raises(make_state):
    state = make_state(hands=HANDS, hints=5)
    with pytest.raises(NotImplementedError):
        state.apply(Play(slot=0))
