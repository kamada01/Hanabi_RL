import pytest
from hanabi_rl.engine.actions import Play
from hanabi_rl.engine.cards import RANKS, Card, Color
from hanabi_rl.engine.state import MAX_SCORE, IllegalActionError

R1, R2, R3, R4, R5 = (Card(Color.RED, r) for r in RANKS)
B1, B2, B3, B4, B5 = (Card(Color.BLUE, r) for r in RANKS)
Y1 = Card(Color.YELLOW, 1)

HANDS = [[R1, R2, R3, R4, R5], [B1, B2, B3, B4, B5]]


# --- successful plays -------------------------------------------------------
def test_play_first_card_of_color(make_state):
    state = make_state(hands=HANDS)
    state.apply(Play(slot=0))  # R1 on empty red
    assert state.fireworks[Color.RED] == 1


def test_playable_card_advances_firework(make_state):
    state = make_state(hands=HANDS, fireworks={Color.RED: 3})
    state.apply(Play(slot=3))  # R4 on red 3
    assert state.fireworks[Color.RED] == 4


def test_successful_play_keeps_lives_and_discard_pile(make_state):
    state = make_state(hands=HANDS, lives=2)
    state.apply(Play(slot=0))
    assert state.lives == 2
    assert state.discard_pile == []


# --- misplays ------------------------------------------------------------------
def test_misplay_too_high(make_state):
    state = make_state(hands=HANDS, lives=2, fireworks={Color.RED: 2})
    state.apply(Play(slot=4))  # R5 on red 2
    assert state.fireworks[Color.RED] == 2
    assert state.discard_pile == [R5]
    assert state.lives == 1


def test_misplay_already_played(make_state):
    state = make_state(hands=HANDS, lives=2, fireworks={Color.RED: 2})
    state.apply(Play(slot=1))  # R2 on red 2
    assert state.fireworks[Color.RED] == 2
    assert state.discard_pile == [R2]
    assert state.lives == 1


def test_misplay_does_not_change_hints(make_state):
    state = make_state(hands=HANDS, hints=5)
    state.apply(Play(slot=4))
    assert state.hints == 5


# --- completing a colour (the 5 bonus) ---------------------------------------
def test_completing_a_color_gives_a_hint(make_state):
    state = make_state(hands=HANDS, hints=5, fireworks={Color.RED: 4})
    state.apply(Play(slot=4))
    assert state.fireworks[Color.RED] == 5
    assert state.hints == 6


def test_completing_a_color_at_max_hints_stays_at_max(make_state):
    state = make_state(hands=HANDS, hints=8, fireworks={Color.RED: 4})
    state.apply(Play(slot=4))
    assert state.hints == 8


def test_completing_a_color_does_not_change_lives(make_state):
    state = make_state(hands=HANDS, lives=2, hints=5, fireworks={Color.RED: 4})
    state.apply(Play(slot=4))
    assert state.lives == 2


# --- drawing ------------------------------------------------------------------------
def test_play_draws_replacement_at_end(make_state):
    state = make_state(hands=HANDS, deck_cards=[Y1])
    state.apply(Play(slot=0))
    assert state.hands[0].cards == (R2, R3, R4, R5, Y1)
    assert len(state.deck) == 0


def test_play_with_empty_deck_shrinks_hand(make_state):
    state = make_state(hands=HANDS)
    state.apply(Play(slot=0))
    assert state.hands[0].cards == (R2, R3, R4, R5)


# --- legality and whose hand ---------------------------------------------------------
def test_play_missing_slot_is_illegal_and_changes_nothing(make_state):
    state = make_state(hands=HANDS, deck_cards=[Y1])
    with pytest.raises(IllegalActionError, match="does not exist"):
        state.apply(Play(slot=5))
    assert state.hands[0].cards == (R1, R2, R3, R4, R5)
    assert state.fireworks[Color.RED] == 0
    assert state.lives == 3
    assert len(state.deck) == 1
    assert state.action_history == []


def test_play_only_affects_current_player(make_state):
    state = make_state(hands=HANDS, current_player=1)
    state.apply(Play(slot=0))  # player 1 plays B1
    assert state.fireworks[Color.BLUE] == 1
    assert state.hands[0].cards == (R1, R2, R3, R4, R5)
    assert state.hands[1].cards == (B2, B3, B4, B5)


# --- end of game -----------------------------------------------------------------------
def test_losing_last_life_ends_game_with_zero_score(make_state):
    state = make_state(hands=HANDS, lives=1, fireworks={Color.BLUE: 3})
    state.apply(Play(slot=4))  # R5 on empty red → misplay
    assert state.lives == 0
    assert state.is_over
    assert state.score == 0  # 0 even though blue was at 3


def test_perfect_game_ends(make_state):
    others = {c: 5 for c in Color if c != Color.RED}
    state = make_state(hands=HANDS, fireworks={**others, Color.RED: 4})
    state.apply(Play(slot=4))  # the final R5
    assert state.score == MAX_SCORE
    assert state.is_over


def test_play_is_recorded_in_history(make_state):
    state = make_state(hands=HANDS)
    state.apply(Play(slot=0))
    assert state.action_history == [Play(slot=0)]
