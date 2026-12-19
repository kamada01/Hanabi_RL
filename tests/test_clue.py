import pytest
from hanabi_rl.engine.actions import Clue
from hanabi_rl.engine.cards import RANKS, Card, Color
from hanabi_rl.engine.knowledge import CardKnowledge
from hanabi_rl.engine.state import IllegalActionError

R1, R2, R3, R4, R5 = (Card(Color.RED, r) for r in RANKS)
B1, G2, B3, Y1, W4 = (
    Card(Color.BLUE, 1),
    Card(Color.GREEN, 2),
    Card(Color.BLUE, 3),
    Card(Color.YELLOW, 1),
    Card(Color.WHITE, 4),
)
Y2 = Card(Color.YELLOW, 2)

#         player 0: all red        player 1: blue in slots 0,2 / rank 1 in slots 0,3
HANDS = [[R1, R2, R3, R4, R5], [B1, G2, B3, Y1, W4]]


# --- effects ---------------------------------------------------------------------
def test_clue_costs_a_hint(make_state):
    state = make_state(hands=HANDS, hints=5)
    state.apply(Clue(target=1, color=Color.BLUE))
    assert state.hints == 4


def test_color_clue_updates_target_knowledge(make_state):
    state = make_state(hands=HANDS)
    state.apply(Clue(target=1, color=Color.BLUE))
    k = state.hands[1].knowledge
    assert k[0].color_options == {Color.BLUE}  # touched
    assert k[2].color_options == {Color.BLUE}  # touched
    for slot in (1, 3, 4):
        assert k[slot].color_options == set(Color) - {
            Color.BLUE
        }  # untouched: "not blue"


def test_rank_clue_updates_target_knowledge(make_state):
    state = make_state(hands=HANDS)
    state.apply(Clue(target=1, rank=1))
    k = state.hands[1].knowledge
    assert k[0].rank_options == {1}
    assert k[3].rank_options == {1}
    for slot in (1, 2, 4):
        assert k[slot].rank_options == set(RANKS) - {1}


def test_color_clue_leaves_rank_knowledge_alone(make_state):
    state = make_state(hands=HANDS)
    state.apply(Clue(target=1, color=Color.BLUE))
    assert all(k.rank_options == set(RANKS) for k in state.hands[1].knowledge)


def test_clue_does_not_change_givers_knowledge(make_state):
    state = make_state(hands=HANDS)
    state.apply(Clue(target=1, color=Color.BLUE))
    assert all(k == CardKnowledge() for k in state.hands[0].knowledge)


def test_clue_does_not_change_cards_or_deck(make_state):
    state = make_state(hands=HANDS, deck_cards=[Y2])
    state.apply(Clue(target=1, rank=1))
    assert state.hands[0].cards == tuple(HANDS[0])
    assert state.hands[1].cards == tuple(HANDS[1])
    assert state.deck.cards == (Y2,)  # nothing drawn
    assert state.discard_pile == []


# --- legality ---------------------------------------------------------------------
def test_clue_with_no_hints_is_illegal_and_changes_nothing(make_state):
    state = make_state(hands=HANDS, hints=0)
    with pytest.raises(IllegalActionError, match="no hints"):
        state.apply(Clue(target=1, color=Color.BLUE))
    assert state.hints == 0
    assert all(k == CardKnowledge() for k in state.hands[1].knowledge)
    assert state.action_history == []


def test_clue_to_yourself_is_illegal(make_state):
    state = make_state(hands=HANDS)
    with pytest.raises(IllegalActionError, match="yourself"):
        state.apply(Clue(target=0, color=Color.RED))


@pytest.mark.parametrize("target", [2, 5])
def test_clue_to_missing_player_is_illegal(make_state, target):
    state = make_state(hands=HANDS)
    with pytest.raises(IllegalActionError, match="does not exist"):
        state.apply(Clue(target=target, color=Color.BLUE))


@pytest.mark.parametrize(
    "clue", [Clue(target=1, color=Color.RED), Clue(target=1, rank=5)]
)
def test_clue_touching_no_cards_is_illegal_and_changes_nothing(make_state, clue):
    state = make_state(hands=HANDS, hints=5)
    with pytest.raises(IllegalActionError, match="at least one card"):
        state.apply(clue)
    assert state.hints == 5
    assert all(
        k == CardKnowledge() for k in state.hands[1].knowledge
    )  # no "not red" leaked
    assert state.action_history == []


# --- whose hand -------------------------------------------------------------------
def test_player_one_can_clue_player_zero(make_state):
    state = make_state(hands=HANDS, current_player=1)
    state.apply(Clue(target=0, color=Color.RED))
    assert all(k.color_options == {Color.RED} for k in state.hands[0].knowledge)


def test_three_player_clue_reaches_only_the_target(make_state):
    greens = [Card(Color.GREEN, r) for r in RANKS]
    state = make_state(hands=[HANDS[0], HANDS[1], greens])
    state.apply(Clue(target=2, color=Color.GREEN))
    assert all(k.color_options == {Color.GREEN} for k in state.hands[2].knowledge)
    assert all(
        k == CardKnowledge() for k in state.hands[1].knowledge
    )  # player 1 untouched


def test_clue_is_recorded_in_history(make_state):
    state = make_state(hands=HANDS)
    state.apply(Clue(target=1, rank=1))
    assert state.action_history == [Clue(target=1, rank=1)]
