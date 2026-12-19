import random

from hanabi_rl.engine.deck import Deck
from hanabi_rl.engine.hand import Hand
from hanabi_rl.engine.cards import Color, RANKS
from hanabi_rl.engine.actions import Action, Discard, Play, Clue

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

    def apply(self, action: Action) -> None:
        """One action for current player, only public way to change game state"""
        if self.is_over:
            raise IllegalActionError("game over")
        match action:
            case Discard(slot=slot):
                self._discard(slot)
            case Play(slot=slot):
                self._play(slot)
            case Clue(target=target, color=color, rank=rank):
                self._clue(target, color, rank)
            case _:
                raise NotImplementedError(f"{type(action).__name__} not implemented yet")
        self.action_history.append(action)

    def _discard(self, slot:int) -> None:
        """Discard card from player's hand, gain hint, draw replacement"""
        if self.hints >= MAXIMUM_HINTS:
            raise IllegalActionError("cannot discard w max number of hints")
        hand = self.hands[self.current_player]
        if slot >= len(hand):
            raise IllegalActionError(f"slot {slot} does not exist in hand length {len(hand)}")

        card = hand.remove(slot)
        self.discard_pile.append(card)
        if self.hints < MAXIMUM_HINTS:
            self.hints += 1
        self._draw_into_hand(self.current_player)

    def _play(self, slot:int) -> None:
        """
        Play card from player's hand, then draw new card into hand
        Is card successfully placed, firework updated
        If misplayed, lose one life and card goes to discard pile
        """
        hand = self.hands[self.current_player]

        if slot >= len(hand):
            raise IllegalActionError(f"slot {slot} does not exist in hand length {len(hand)}")
        card = hand.remove(slot)
        self._draw_into_hand(self.current_player)

        if card.rank == self.fireworks[card.color] + 1:
            self.fireworks[card.color] += 1
            if card.rank == max(RANKS) and self.hints < MAXIMUM_HINTS:
                self.hints += 1

        else:
            self.lives -= 1
            self.discard_pile.append(card)

    def _clue(self, target: int, color: Color|None, rank: int|None) -> None:
        """
        Update card knowledge (color OR rank) for targeted player given clue 
        """
        if self.hints <= 0:
            raise IllegalActionError(f"no hints, {self.hints} left")
        if target >= self.num_players or target < 0:
            raise IllegalActionError(f"Chose {target}, player does not exist")
        if target == self.current_player:
            raise IllegalActionError(f"Cannot give clue to yourself (player {target})")
        
        hand = self.hands[target]
        if color is not None:
            if not hand.slots_with_color(color):
                raise IllegalActionError(f"Hint must touch at least one card, hand has no color {color}s")
            hand.update_color_clue(color)

        elif rank is not None:
            if not hand.slots_with_rank(rank):
                raise IllegalActionError(f"Hint must touch at least one card, hand has no rank {rank}s")
            hand.update_rank_clue(rank)

        self.hints -= 1

    def _draw_into_hand(self, player: int) -> None:
        """Player gets card on top of deck if any left"""
        if self.deck:
            self.hands[player].add(self.deck.draw())