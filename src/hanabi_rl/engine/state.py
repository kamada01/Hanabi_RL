import random
from hanabi_rl.engine.deck import Deck
from hanabi_rl.engine.hand import Hand
from hanabi_rl.engine.cards import Color, RANKS

# parameters
MAXIMUM_HINTS = 8
STARTING_LIVES = 3
HAND_SIZE_PER_PLAYER_COUNT = {
    2: 5,
    3: 5,
    4: 4,
    5: 4,
}
PLAYER_COUNT = tuple(HAND_SIZE_PER_PLAYER_COUNT)
MAX_SCORE = len(Color)*len(RANKS)

class IllegalActionError(Exception):
    """Raised when action breaks rules in current state"""

class GameState:

    def __init__(self, num_players: int, deck: Deck) -> None:
        """start game, initialize variables, deal hands"""
        if num_players not in PLAYER_COUNT:
            raise ValueError(f"Player count must be in {PLAYER_COUNT}, current player count = {num_players}")
        self.num_players = num_players
        self.deck = deck
        self.hands = self._deal()
        self.fireworks = dict.fromkeys(Color, 0)
        self.discard_pile = []
        self.hints = MAXIMUM_HINTS
        self.lives = STARTING_LIVES
        self.current_player = 0
        self.final_round = None
        self.action_history = []

    def _deal(self):
        """ Remove cards from deck in round-robin order to form players' hands """
        hands = [Hand() for _ in range(self.num_players)]
        hand_size = HAND_SIZE_PER_PLAYER_COUNT[self.num_players]
        if len(self.deck) < hand_size*self.num_players:
            raise ValueError(f"Insufficient cards available for dealing, deck size = {len(self.deck)}")
        for _ in range(hand_size):
            for hand in hands:
                dealt_card = self.deck.draw()
                hand.add(dealt_card)
        return hands

    @classmethod
    def new_game(cls, num_players: int, rng: random.Random) -> "GameState":
        deck = Deck.shuffled(rng)
        return cls(num_players, deck)

    @property
    def score(self) -> int:
        if self.lives == 0:
            return 0
        return sum(self.fireworks.values())

    @property
    def is_over(self) -> bool:
        if self.lives == 0 or self.score == MAX_SCORE:
            return True
        return False
        # TODO when last player acts in final round
