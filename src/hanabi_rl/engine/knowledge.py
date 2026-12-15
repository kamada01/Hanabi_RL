from dataclasses import dataclass, field
from hanabi_rl.engine.cards import Color, RANKS

@dataclass
class CardKnowledge:
    color_options: set[Color] = field(default_factory=lambda: set(Color))
    rank_options: set[int] = field(default_factory=lambda: set(RANKS))

    def update_color_clue(self, color: Color, touched: bool) -> None:
        if touched:
            self.color_options = {color}
        else:
            self.color_options.discard(color)

    def update_rank_clue(self, rank: int, touched: bool) -> None:
        if touched:
            self.rank_options = {rank}
        else:
            self.rank_options.discard(rank)