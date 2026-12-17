import pytest
from hanabi_rl.engine.deck import Deck
from hanabi_rl.engine.state import (
    HAND_SIZE_PER_PLAYER_COUNT,
    MAXIMUM_HINTS,
    STARTING_LIVES,
    GameState,
)


@pytest.fixture
def make_state():
    def _make(
        hands,
        deck_cards=None,
        hints=MAXIMUM_HINTS,
        lives=STARTING_LIVES,
        fireworks=None,
        current_player=0,
    ):

        # Validate player count and hand size
        num_players = len(hands)
        if num_players not in HAND_SIZE_PER_PLAYER_COUNT:
            raise ValueError(f"unsupported player count {num_players}")

        hand_size = HAND_SIZE_PER_PLAYER_COUNT[num_players]
        if not all(len(h) == hand_size for h in hands):
            raise ValueError(f"got {[len(h) for h in hands]}, need {hand_size}")

        # Build deck order by interleaving hands
        if deck_cards is None:
            deck_cards = []
        order = [card for group in zip(*hands) for card in group]

        # create game
        state = GameState(num_players, Deck(order + deck_cards))

        # override params
        state.hints = hints
        state.lives = lives
        state.current_player = current_player

        # if unspecified, fireworks for each color stay at 0
        if fireworks is not None:
            state.fireworks.update(fireworks)
        return state

    return _make
